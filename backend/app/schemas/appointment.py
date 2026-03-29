from datetime import date, datetime
from pydantic import BaseModel


class AppointmentCreate(BaseModel):
    baby_id: int
    appointment_date: date
    session_id: str
    time_slot: str  # "10:00" or "walk-in"
    notes: str = ""


class AppointmentUpdate(BaseModel):
    notes: str | None = None
    time_slot: str | None = None


class AppointmentResponse(BaseModel):
    id: int
    baby_id: int
    baby_name: str = ""
    appointment_date: date
    day_of_week: str
    week_number: int
    session_id: str
    doctor: str
    exam_type: str
    time_slot: str
    slot_type: str
    notes: str
    reminder_sent: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# --- Calendar response schemas ---

class SlotInfo(BaseModel):
    time: str
    is_booked: bool
    booked_by_baby_id: int | None = None
    booked_by_baby_name: str | None = None


class SessionAvailability(BaseModel):
    session_id: str
    doctor: str
    exam_type: str
    exam_type_label: str
    exam_type_color: str
    location: str
    time_range: tuple[str, str]
    slot_type: str  # "fixed" | "walk_in"
    slots: list[SlotInfo]
    max_walk_in: int | None = None
    booked_walk_in_count: int = 0
    notes: str
    is_available: bool  # week restriction applied


class DayCalendar(BaseModel):
    date: date
    day_of_week: str
    day_of_week_zh: str
    has_clinic: bool
    sessions: list[SessionAvailability]
    existing_appointments: list[AppointmentResponse]


class WeekCalendar(BaseModel):
    week_number: int
    week_label: str  # "第1週"
    days: list[DayCalendar]


class BabyCalendar(BaseModel):
    baby_id: int
    baby_name: str
    birth_date: date
    full_moon_date: date
    full_moon_label: str  # "滿月日: 2025-04-20 → 預約從此日起算"
    weeks: list[WeekCalendar]
