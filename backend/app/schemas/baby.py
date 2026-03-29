from datetime import date, datetime
from pydantic import BaseModel, EmailStr


class BabyCreate(BaseModel):
    name: str
    birth_date: date
    gender: str = "unknown"
    parent_name: str
    parent_email: EmailStr
    parent_phone: str = ""
    notes: str = ""


class BabyUpdate(BaseModel):
    name: str | None = None
    gender: str | None = None
    parent_name: str | None = None
    parent_email: EmailStr | None = None
    parent_phone: str | None = None
    notes: str | None = None


class BabySummary(BaseModel):
    id: int
    name: str
    birth_date: date
    full_moon_date: date
    gender: str
    parent_name: str
    parent_email: str
    appointment_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class BabyDetail(BaseModel):
    id: int
    name: str
    birth_date: date
    full_moon_date: date
    gender: str
    parent_name: str
    parent_email: str
    parent_phone: str
    view_token: str
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}
