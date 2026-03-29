from datetime import date, datetime
from sqlalchemy import Integer, String, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    baby_id: Mapped[int] = mapped_column(Integer, ForeignKey("babies.id"), nullable=False)

    appointment_date: Mapped[date] = mapped_column(Date, nullable=False)
    day_of_week: Mapped[str] = mapped_column(String(10), nullable=False)  # Tuesday, Wednesday, ...
    week_number: Mapped[int] = mapped_column(Integer, nullable=False)  # 1-8 relative to full_moon_date

    session_id: Mapped[str] = mapped_column(String(50), nullable=False)  # from clinic_schedule
    doctor: Mapped[str] = mapped_column(String(50), nullable=False)
    exam_type: Mapped[str] = mapped_column(String(50), nullable=False)
    time_slot: Mapped[str] = mapped_column(String(10), nullable=False)  # "10:00" or "walk-in"
    slot_type: Mapped[str] = mapped_column(String(10), nullable=False)  # "fixed" or "walk_in"

    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    reminder_sent: Mapped[bool] = mapped_column(Boolean, default=False)
    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("np_users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    baby: Mapped["Baby"] = relationship("Baby", back_populates="appointments")
