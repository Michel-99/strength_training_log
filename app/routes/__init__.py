from fastapi import APIRouter

from app.routes import analysis, auth, overview, polar, sessions, workouts

router = APIRouter()
router.include_router(auth.router)
router.include_router(workouts.router)
router.include_router(sessions.router)
router.include_router(analysis.router)
router.include_router(overview.router)
router.include_router(polar.router)
