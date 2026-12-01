from fastapi import APIRouter, Depends

from app import models
from app.db import User
from app.routes.deps import get_current_user
from app.service import overview

router = APIRouter()


@router.get("/overview", response_model=models.OverviewData)
def get_overview(
    days: int = 30, tz: str = "UTC", user: User = Depends(get_current_user)
):
    """Strength, endurance and recovery per day, plus a 7-day summary."""
    return overview.get_overview(user.id, max(1, min(days, 90)), tz)
