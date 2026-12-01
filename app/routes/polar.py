import os

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import RedirectResponse

from app import polar_sync
from app.db import User
from app.polar import PolarClient, PolarError
from app.routes.deps import get_current_user

router = APIRouter()


def _polar_client() -> PolarClient:
    try:
        return PolarClient.from_env()
    except RuntimeError:
        raise HTTPException(status_code=503, detail="Polar is not configured")


@router.get("/polar/status")
def polar_status(user: User = Depends(get_current_user)):
    """Whether Polar is configured on the server and linked for this user."""
    configured = bool(
        os.environ.get("POLAR_CLIENT_ID") and os.environ.get("POLAR_CLIENT_SECRET")
    )
    return {"configured": configured, **polar_sync.get_status(user.id)}


@router.get("/polar/connect-url")
def polar_connect_url(user: User = Depends(get_current_user)):
    """URL the browser should open to let the user grant Polar access."""
    client = _polar_client()
    return {"url": client.authorization_url(state=polar_sync.create_state(user.id))}


@router.get("/polar/callback")
def polar_callback(code: str = "", state: str = "", error: str = ""):
    """Polar redirects here after the user approves (or denies) access."""
    user_id = polar_sync.read_state(state)
    if error or not code or user_id is None:
        return RedirectResponse("/?polar=denied#/analysis")

    client = _polar_client()
    try:
        token = client.exchange_code(code)
        client.register_user(token.access_token, member_id=str(user_id))
        polar_sync.save_connection(user_id, token)
        polar_sync.sync_user(client, user_id)
    except PolarError:
        return RedirectResponse("/?polar=error#/analysis")
    return RedirectResponse("/?polar=connected#/analysis")


@router.post("/polar/sync")
def polar_sync_now(user: User = Depends(get_current_user)):
    """Pull the latest Polar data into the database."""
    try:
        return polar_sync.sync_user(_polar_client(), user.id)
    except LookupError:
        raise HTTPException(status_code=400, detail="Polar is not connected")
    except PolarError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
