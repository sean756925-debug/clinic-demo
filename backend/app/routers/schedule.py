from fastapi import APIRouter, Depends
from app.models.np_user import NPUser
from app.services.auth_service import get_current_user
from app.data.clinic_schedule import CLINIC_SCHEDULE, EXAM_TYPE_COLORS, EXAM_TYPE_LABELS

router = APIRouter(prefix="/api/schedule", tags=["schedule"])


@router.get("/reference")
def get_schedule_reference(current_user: NPUser = Depends(get_current_user)):
    return {
        "schedule": CLINIC_SCHEDULE,
        "exam_type_colors": EXAM_TYPE_COLORS,
        "exam_type_labels": EXAM_TYPE_LABELS,
    }
