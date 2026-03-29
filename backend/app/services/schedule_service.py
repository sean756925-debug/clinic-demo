"""
Schedule service: given a specific date, return available clinic sessions and slots.
Applies week restrictions and queries existing bookings.
"""
from datetime import date
from sqlalchemy.orm import Session

from app.data.clinic_schedule import CLINIC_SCHEDULE, EXAM_TYPE_LABELS, EXAM_TYPE_COLORS, NO_CLINIC_DAYS
from app.schemas.appointment import SessionAvailability, SlotInfo
from app.models.appointment import Appointment


def _get_weekday_occurrence_in_month(d: date) -> int:
    """Return which occurrence of this weekday in the month (1st, 2nd, 3rd, 4th)."""
    # Count how many times this weekday has appeared in the month up to and including d
    count = 0
    day = date(d.year, d.month, 1)
    while day <= d:
        if day.weekday() == d.weekday():
            count += 1
        day = date(day.year, day.month, day.day + 1) if day.day < 28 else _next_day(day)
    return count


def _next_day(d: date) -> date:
    return d + __import__("datetime").timedelta(days=1)


def _is_session_active_on_date(session: dict, target_date: date) -> bool:
    """Check if a session's week_restriction allows it on this specific date."""
    restriction = session.get("week_restriction")
    if restriction is None:
        return True

    if restriction == "1st_3rd":
        # Only on the 1st and 3rd occurrence of this weekday in the month
        occ = _get_weekday_occurrence_in_month(target_date)
        return occ in (1, 3)

    if restriction == "even_week":
        # Only on even ISO calendar weeks
        iso_week = target_date.isocalendar()[1]
        return iso_week % 2 == 0

    return True


def get_sessions_for_date(target_date: date, db: Session) -> list[SessionAvailability]:
    """
    Return all clinic sessions available on target_date, with slot availability
    based on existing appointments in the database.
    """
    day_name = target_date.strftime("%A")  # "Tuesday", "Wednesday", etc.

    if day_name in NO_CLINIC_DAYS or day_name not in CLINIC_SCHEDULE:
        return []

    sessions_def = CLINIC_SCHEDULE[day_name]

    # Fetch all appointments on this date for slot conflict detection
    existing = db.query(Appointment).filter(
        Appointment.appointment_date == target_date
    ).all()
    booked_map: dict[str, list[Appointment]] = {}
    for appt in existing:
        booked_map.setdefault(appt.session_id, []).append(appt)

    result: list[SessionAvailability] = []
    for sess in sessions_def:
        session_id = sess["session_id"]
        is_active = _is_session_active_on_date(sess, target_date)
        booked_appts = booked_map.get(session_id, [])

        if sess["slot_type"] == "fixed":
            booked_times = {a.time_slot for a in booked_appts}
            slots = [
                SlotInfo(
                    time=t,
                    is_booked=t in booked_times,
                    booked_by_baby_id=next((a.baby_id for a in booked_appts if a.time_slot == t), None),
                    booked_by_baby_name=next((a.baby.name for a in booked_appts if a.time_slot == t), None),
                )
                for t in sess["slots"]
            ]
        else:
            # walk-in: no specific time slots
            slots = []

        exam_type = sess["exam_type"]
        result.append(SessionAvailability(
            session_id=session_id,
            doctor=sess["doctor"],
            exam_type=exam_type,
            exam_type_label=EXAM_TYPE_LABELS.get(exam_type, exam_type),
            exam_type_color=EXAM_TYPE_COLORS.get(exam_type, "bg-gray-100 text-gray-800"),
            location=sess.get("location", ""),
            time_range=sess["time_range"],
            slot_type=sess["slot_type"],
            slots=slots,
            max_walk_in=sess.get("max_walk_in"),
            booked_walk_in_count=len(booked_appts) if sess["slot_type"] == "walk_in" else 0,
            notes=sess.get("notes", ""),
            is_available=is_active,
        ))

    return result


def get_session_by_id(session_id: str) -> dict | None:
    """Look up a session definition by its session_id."""
    for day_sessions in CLINIC_SCHEDULE.values():
        for sess in day_sessions:
            if sess["session_id"] == session_id:
                return sess
    return None
