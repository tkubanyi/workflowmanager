from fastapi import APIRouter, Request

from app.auth import get_session_user, require_user
from app.storage import list_rpa_jobs

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/me")
def current_user(request: Request):
    user = get_session_user(request)
    if not user:
        return {"authenticated": False}
    return {"authenticated": True, "user": user.model_dump()}


@router.get("/rpa/jobs")
def rpa_jobs(request: Request):
    require_user(request)
    return list_rpa_jobs()
