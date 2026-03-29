from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.appointment import Appointment
from app.models.baby import Baby
from app.models.np_user import NPUser
from app.schemas.appointment import AppointmentCreate, AppointmentUpdate, AppointmentResponse
from app.services.auth_service import get_current_user
from app.services.calendar_service import get_week_number, DAY_OF_WEEK_ZH
from app.services.schedule_service import get_session_by_id

router = APIRouter(prefix="/api/appointments", tags=["appointments"])


@router.get("", response_model=list[AppointmentResponse])
def list_appointments(
    baby_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    query = db.query(Appointment)
    if baby_id:
        query = query.filter(Appointment.baby_id == baby_id)
    appts = query.order_by(Appointment.appointment_date).all()
    return [
        AppointmentResponse(
            **{k: v for k, v in appt.__dict__.items() if not k.startswith("_")},
            baby_name=appt.baby.name if appt.baby else "",
        )
        for appt in appts
    ]


@router.post("", response_model=AppointmentResponse, status_code=201)
def create_appointment(
    body: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    baby = db.query(Baby).filter(Baby.id == body.baby_id).first()
    if not baby:
        raise HTTPException(status_code=404, detail="找不到此寶寶")

    session_def = get_session_by_id(body.session_id)
    if not session_def:
        raise HTTPException(status_code=400, detail="無效的門診 session_id")

    # Check for duplicate: same baby, same session, same date
    existing = db.query(Appointment).filter(
        Appointment.baby_id == body.baby_id,
        Appointment.session_id == body.session_id,
        Appointment.appointment_date == body.appointment_date,
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="此寶寶在此門診已有預約")

    # For fixed slots: check the slot isn't taken by another baby
    if session_def["slot_type"] == "fixed" and body.time_slot != "walk-in":
        slot_conflict = db.query(Appointment).filter(
            Appointment.session_id == body.session_id,
            Appointment.appointment_date == body.appointment_date,
            Appointment.time_slot == body.time_slot,
        ).first()
        if slot_conflict:
            raise HTTPException(status_code=409, detail=f"時段 {body.time_slot} 已被預約")

    day_name = body.appointment_date.strftime("%A")
    week_number = get_week_number(body.appointment_date, baby.full_moon_date)

    appt = Appointment(
        baby_id=body.baby_id,
        appointment_date=body.appointment_date,
        day_of_week=day_name,
        week_number=week_number,
        session_id=body.session_id,
        doctor=session_def["doctor"],
        exam_type=session_def["exam_type"],
        time_slot=body.time_slot,
        slot_type=session_def["slot_type"],
        notes=body.notes,
        created_by=current_user.id,
    )
    db.add(appt)
    db.commit()
    db.refresh(appt)
    return AppointmentResponse(
        **{k: v for k, v in appt.__dict__.items() if not k.startswith("_")},
        baby_name=baby.name,
    )


@router.put("/{appt_id}", response_model=AppointmentResponse)
def update_appointment(
    appt_id: int,
    body: AppointmentUpdate,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="找不到此預約")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(appt, field, value)
    db.commit()
    db.refresh(appt)
    return AppointmentResponse(
        **{k: v for k, v in appt.__dict__.items() if not k.startswith("_")},
        baby_name=appt.baby.name if appt.baby else "",
    )


@router.delete("/{appt_id}", status_code=204)
def delete_appointment(
    appt_id: int,
    db: Session = Depends(get_db),
    current_user: NPUser = Depends(get_current_user),
):
    appt = db.query(Appointment).filter(Appointment.id == appt_id).first()
    if not appt:
        raise HTTPException(status_code=404, detail="找不到此預約")
    db.delete(appt)
    db.commit()
