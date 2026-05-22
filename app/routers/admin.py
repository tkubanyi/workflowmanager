from fastapi import APIRouter, Request

from app.auth import require_user
from app.models import Role
from app.storage import get_workflow, list_workflows, save_workflow

router = APIRouter(prefix="/api/admin", tags=["admin-api"])


@router.get("/workflows")
def api_list_workflows(request: Request):
    require_user(request, roles=[Role.ADMIN])
    return list_workflows()


@router.get("/workflows/{workflow_id}")
def api_get_workflow(request: Request, workflow_id: str):
    require_user(request, roles=[Role.ADMIN])
    wf = get_workflow(workflow_id)
    if not wf:
        return {"error": "not_found"}
    return wf


@router.put("/workflows/{workflow_id}")
async def api_save_workflow(request: Request, workflow_id: str):
    require_user(request, roles=[Role.ADMIN])
    body = await request.json()
    existing = get_workflow(workflow_id) or {}
    merged = {**existing, **body, "id": workflow_id}
    return save_workflow(merged)
