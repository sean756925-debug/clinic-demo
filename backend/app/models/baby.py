from datetime import date, datetime
from sqlalchemy import Integer, String, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Baby(Base):
    __tablename__ = "babies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    birth_date: Mapped[date] = mapped_column(Date, nullable=False)
    full_moon_date: Mapped[date] = mapped_column(Date, nullable=False)  # birth_date + 1 month
    gender: Mapped[str] = mapped_column(String(10), nullable=False, default="unknown")  # male/female/unknown
    parent_name: Mapped[str] = mapped_column(String(50), nullable=False)
    parent_email: Mapped[str] = mapped_column(String(200), nullable=False)
    parent_phone: Mapped[str] = mapped_column(String(20), nullable=False, default="")
    view_token: Mapped[str] = mapped_column(String(36), unique=True, nullable=False)  # UUID v4
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")
    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("np_users.id"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    created_by_user: Mapped["NPUser"] = relationship("NPUser", back_populates="babies")
    appointments: Mapped[list["Appointment"]] = relationship(
        "Appointment", back_populates="baby", cascade="all, delete-orphan"
    )
