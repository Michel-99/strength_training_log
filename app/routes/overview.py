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


@router.get("/overview/summary", response_model=models.OverviewSummary)
def get_daily_report(tz: str = "UTC", user: User = Depends(get_current_user)):
    overview_hr_hrv = overview.get_HR_HRV_day(user.id, tz_name=tz)
    days_since_last_workout = overview.get_days_since_last_workout(user.id)
    return {
        "hrv_data": overview_hr_hrv["hrv_data"],
        "days_since_last_workout": days_since_last_workout,
    }
