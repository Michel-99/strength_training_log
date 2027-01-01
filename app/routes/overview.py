from fastapi import APIRouter, Depends, Query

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


@router.get("/overview/calendar", response_model=models.CalendarMonth)
def get_calendar_month(
    year: int = Query(ge=2000, le=2100),
    month: int = Query(ge=1, le=12),
    tz: str = "UTC",
    user: User = Depends(get_current_user),
):
    """Session count per local day for one whole calendar month."""
    return overview.get_calendar_month(user.id, year, month, tz)


@router.get("/overview/summary", response_model=models.OverviewDailyReport)
def get_daily_report(tz: str = "UTC", user: User = Depends(get_current_user)):
    """Daily report for the overview tiles: sleep-time HR/HRV, days since last session."""
    hrv = overview.get_HR_HRV_day(user.id, tz)
    return {
        "hrv_data": hrv["hrv_data"],
        "days_since_last_workout": overview.get_days_since_last_workout(user.id, tz),
    }
