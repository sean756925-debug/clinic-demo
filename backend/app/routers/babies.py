import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.baby import Baby
from app.models.np_user import NPUser
from app.schemas.baby import BabyCreate, BabyUpdate, BabySummary, BabyDetail
from app.schemas.appointment import BabyCalendar, WeekCalendar, DayCalendar, AppointmentResponse
from app.services.auth_service import get_current_user
from app.services.calendar_service import (
    calculate_full_moon_date,
    generate_8_week_dates,
    get_week_number,
    DAY_OF_WEEK_ZH,
)
from app.services.schedule_service import get_sessions_for_date
from app.services.email_service import send_appointment_email
from app.data.clinic_schedule import NO_CLINIC_DAYS

router = APIRouter(prefix="/api/babies", tags=["babies"])


@router.get("", response_model=list[BabySummary])
def list_babies(
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    babies = db.query(Baby).order_by(Baby.created_at.desc()).all()
    result = []
    for b in babies:
        result.append(BabySummary(
            id=b.id,
            name=b.name,
            birth_date=b.birth_date,
            full_moon_date=b.full_moon_date,
            gender=b.gender,
            parent_name=b.parent_name,
            parent_email=b.parent_email,
            appointment_count=len(b.appointments),
            created_at=b.created_at,
        ))
    return result


@router.post("", response_model=BabyDetail, status_code=201)
def create_baby(
    body: BabyCreate,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    full_moon_date = calculate_full_moon_date(body.birth_date)
    baby = Baby(
        name=body.name,
        birth_date=body.birth_date,
        full_moon_date=full_moon_date,
        gender=body.gender,
        parent_name=body.parent_name,
        parent_email=str(body.parent_email),
        parent_phone=body.parent_phone,
        view_token=str(uuid.uuid4()),
        notes=body.notes,
        created_by=current_user.id,
    )
    db.add(baby)
    db.commit()
    db.refresh(baby)
    return baby


@router.get("/{baby_id}", response_model=BabyDetail)
def get_baby(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")
    return baby


@router.put("/{baby_id}", response_model=BabyDetail)
def update_baby(
    baby_id: int,
    body: BabyUpdate,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(baby, field, value)
    db.commit()
    db.refresh(baby)
    return baby


@router.delete("/{baby_id}", status_code=204)
def delete_baby(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")
    db.delete(baby)
    db.commit()


@router.get("/{baby_id}/calendar", response_model=BabyCalendar)
def get_baby_calendar(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")

    full_moon_date = baby.full_moon_date
    weeks_dates = generate_8_week_dates(full_moon_date)

    weeks: list[WeekCalendar] = []
    for week_idx, week_days in enumerate(weeks_dates):
        week_number = week_idx + 1
        day_calendars: list[DayCalendar] = []

        for d in week_days:
            day_name = d.strftime("%A")
            has_clinic = day_name not in NO_CLINIC_DAYS
            sessions = get_sessions_for_date(d, db) if has_clinic else []
            existing = [
                AppointmentResponse(
                    id=a.id,
                    baby_id=a.baby_id,
                    baby_name=baby.name,
                    appointment_date=a.appointment_date,
                    day_of_week=a.day_of_week,
                    week_number=a.week_number,
                    session_id=a.session_id,
                    doctor=a.doctor,
                    exam_type=a.exam_type,
                    time_slot=a.time_slot,
                    slot_type=a.slot_type,
                    notes=a.notes,
                    reminder_sent=a.reminder_sent,
                    created_at=a.created_at,
                )
                for a in baby.appointments
                if a.appointment_date == d
            ]
            day_calendars.append(DayCalendar(
                date=d,
                day_of_week=day_name,
                day_of_week_zh=DAY_OF_WEEK_ZH.get(day_name, day_name),
                has_clinic=has_clinic,
                sessions=sessions,
                existing_appointments=existing,
            ))

        weeks.append(WeekCalendar(
            week_number=week_number,
            week_label=f"第 {week_number} 週",
            days=day_calendars,
        ))

    return BabyCalendar(
        baby_id=baby.id,
        baby_name=baby.name,
        birth_date=baby.birth_date,
        full_moon_date=full_moon_date,
        full_moon_label=f"滿月日：{full_moon_date} → 預約從此日起算",
        weeks=weeks,
    )


@router.post("/{baby_id}/send-reminder", status_code=200)
def send_reminder(
    baby_id: int,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")

    appointments_data = [
        {
            "appointment_date": a.appointment_date,
            "day_of_week": a.day_of_week,
            "doctor": a.doctor,
            "exam_type": a.exam_type,
            "time_slot": a.time_slot,
        }
        for a in baby.appointments
    ]

    sent = send_appointment_email(
        to_email=baby.parent_email,
        baby_name=baby.name,
        birth_date=baby.birth_date,
        full_moon_date=baby.full_moon_date,
        appointments=appointments_data,
        view_token=baby.view_token,
    )

    # Mark all appointments as reminder_sent
    if sent:
        for a in baby.appointments:
            a.reminder_sent = True
        db.commit()

    return {"sent": sent, "to": baby.parent_email}
