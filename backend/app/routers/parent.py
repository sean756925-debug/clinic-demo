"""
Public parent-facing endpoints — no authentication, token-based access only.
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy.orm import Session
from icalendar import Calendar, Event
from datetime import datetime, date
import uuid as _uuid

from app.database import get_db
from app.models.baby import Baby

router = APIRouter(prefix="/api/parent", tags=["parent"])

DAY_ZH = {
    "Monday": "週一", "Tuesday": "週二", "Wednesday": "週三",
    "Thursday": "週四", "Friday": "週五", "Saturday": "週六", "Sunday": "週日",
}


@router.get("/{view_token}")
def get_parent_view(view_token: str, db: Session = Depends(get_db)):
    baby = db.query(Baby).filter(Baby.view_token == view_token).first()
    if not baby:
        raise HTTPException(status_code=404, detail="連結無效或已失效")

    appointments = [
        {
            "id": a.id,
            "appointment_date": str(a.appointment_date),
            "day_of_week": a.day_of_week,
            "day_of_week_zh": DAY_ZH.get(a.day_of_week, a.day_of_week),
            "week_number": a.week_number,
            "doctor": a.doctor,
            "exam_type": a.exam_type,
            "time_slot": a.time_slot,
            "slot_type": a.slot_type,
            "notes": a.notes,
        }
        for a in sorted(baby.appointments, key=lambda x: x.appointment_date)
    ]

    return {
        "baby_name": baby.name,
        "birth_date": str(baby.birth_date),
        "full_moon_date": str(baby.full_moon_date),
        "full_moon_label": f"滿月日：{baby.full_moon_date} → 預約從此日起算",
        "parent_name": baby.parent_name,
        "appointments": appointments,
    }


@router.get("/{view_token}/ical")
def download_ical(view_token: str, db: Session = Depends(get_db)):
    """Download appointments as .ics calendar file."""
    baby = db.query(Baby).filter(Baby.view_token == view_token).first()
    if not baby:
        raise HTTPException(status_code=404, detail="連結無效或已失效")

    cal = Calendar()
    cal.add("prodid", "-//民權院區兒超預約//TW")
    cal.add("version", "2.0")
    cal.add("calscale", "GREGORIAN")
    cal.add("x-wr-calname", f"{baby.name} 的兒超預約")

    for a in baby.appointments:
        event = Event()
        event.add("uid", str(_uuid.uuid4()))
        slot = a.time_slot if a.time_slot != "walk-in" else "09:00"
        hour, minute = map(int, slot.split(":"))
        dt_start = datetime(a.appointment_date.year, a.appointment_date.month,
                            a.appointment_date.day, hour, minute)
        event.add("dtstart", dt_start)
        event.add("summary", f"{baby.name} {a.exam_type} - {a.doctor}")
        event.add("description", f"醫師：{a.doctor}\n項目：{a.exam_type}\n時段：{a.time_slot}")
        cal.add_component(event)

    return Response(
        content=cal.to_ical(),
        media_type="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="{baby.name}_appointments.ics"'},
    )


@router.get("/{view_token}/schedule-reference")
def get_schedule_reference(view_token: str, db: Session = Depends(get_db)):
    """Return the static clinic schedule for frontend rendering."""
    baby = db.query(Baby).filter(Baby.view_token == view_token).first()
    if not baby:
        raise HTTPException(status_code=404, detail="連結無效或已失效")

    from app.data.clinic_schedule import CLINIC_SCHEDULE, EXAM_TYPE_COLORS, EXAM_TYPE_LABELS
    return {
        "schedule": CLINIC_SCHEDULE,
        "exam_type_colors": EXAM_TYPE_COLORS,
        "exam_type_labels": EXAM_TYPE_LABELS,
    }
