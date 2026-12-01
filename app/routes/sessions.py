from fastapi import APIRouter, HTTPException, Depends

from app import models
from app.db import User
from app.routes.deps import get_current_user
from app.service import session

router = APIRouter()


@router.post("/sessions", response_model=models.SessionOut, status_code=201)
def start_session(
    payload: models.SessionCreate, user: User = Depends(get_current_user)
):
    """Explicitly starts a new training session now; later logging attaches to it."""
    return session.start_session(user.id, payload.tz)


@router.get("/sessions/current", response_model=models.SessionOut | None)
def current_session(tz: str = "UTC", user: User = Depends(get_current_user)):
    """The latest session of today (local day in `tz`), or null if none exists yet."""
    return session.get_current_session(user.id, tz)


@router.post("/sessions/current/feedback", response_model=models.SessionOut)
def current_session_feedback(
    payload: models.SessionFeedbackIn, user: User = Depends(get_current_user)
):
    """Find-or-create today's session and partially update its RPE/notes."""
    return session.save_current_feedback(user.id, payload)


@router.post(
    "/sessions/{session_id}/feedback", response_model=models.SessionOut
)
def session_feedback(
    session_id: int,
    payload: models.SessionFeedbackUpdate,
    user: User = Depends(get_current_user),
):
    """Repair endpoint: update RPE/notes of one of the caller's own sessions."""
    updated = session.save_feedback(user.id, session_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return updated
