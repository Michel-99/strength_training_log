from typing import List

from fastapi import APIRouter, Depends

from app import models
from app.db import User
from app.routes.deps import get_current_user
from app.service import analysis

router = APIRouter()


@router.get("/exercises", response_model=List[str])
def list_exercises(user: User = Depends(get_current_user)):
    """Returns a sorted list of unique exercise names."""
    return analysis.get_exercises(user.id)


@router.get("/analysis", response_model=models.AnalysisData)
def get_analysis(
    exercise: str,
    days: int = 0,
    tz: str = "UTC",
    user: User = Depends(get_current_user),
):
    """Volume and max weight per session for an exercise (days=0 means all time)."""
    return analysis.get_analysis_data(exercise, user.id, max(0, days), tz)
