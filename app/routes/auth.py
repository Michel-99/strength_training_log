from fastapi import APIRouter, HTTPException, Depends

from app import models, ratelimit
from app.service import auth

router = APIRouter()


@router.post("/auth/register", response_model=models.AuthResponse, status_code=201)
def register(
    payload: models.AuthRegister, _: None = Depends(ratelimit.limit_auth)
):
    """Registers a new account and returns an access token."""
    try:
        user, token = auth.register_user(payload)
        return models.AuthResponse(access_token=token, email=user.email)
    except ValueError as exc:
        detail = str(exc)
        if detail == "Email already registered":
            raise HTTPException(status_code=409, detail=detail)
        raise HTTPException(status_code=400, detail=detail)


@router.post("/auth/login", response_model=models.AuthResponse)
def login(payload: models.AuthLogin, _: None = Depends(ratelimit.limit_auth)):
    """Authenticates with email/password and returns an access token."""
    try:
        user, token = auth.login_user(payload)
        return models.AuthResponse(access_token=token, email=user.email)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
