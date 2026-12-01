from typing import List

from fastapi import APIRouter, HTTPException, Depends

from app import models
from app.db import User
from app.routes.deps import get_current_user
from app.service import log

router = APIRouter()


@router.post("/workouts", response_model=models.WorkoutOut, status_code=201)
def create_workout(
    workout: models.WorkoutCreate, user: User = Depends(get_current_user)
):
    """Logs a new workout entry."""
    return log.add_workout(workout, user.id)


@router.post("/workouts/batch", response_model=List[models.WorkoutOut], status_code=201)
def create_workout_sets(
    payload: models.WorkoutBatchCreate, user: User = Depends(get_current_user)
):
    """Logs one exercise with several sets (each with its own weight and reps)."""
    return log.add_workout_sets(payload, user.id)


@router.get("/workouts/latest", response_model=models.LatestWorkout)
def latest_workout(tz: str = "UTC", user: User = Depends(get_current_user)):
    """The most recent training day (in the caller's time zone), grouped by exercise."""
    return log.get_latest_workout(user.id, tz)


@router.get("/workouts", response_model=List[models.WorkoutOut])
def list_workouts(user: User = Depends(get_current_user)):
    """Returns all workouts ordered by most recent first."""
    return log.get_workouts(user.id)


@router.delete("/workouts/{workout_id}", status_code=204)
def remove_workout(workout_id: int, user: User = Depends(get_current_user)):
    """Deletes a workout by its ID."""
    deleted = log.delete_workout(workout_id, user.id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Workout not found")
