from fastapi import APIRouter, Form, Request, Response
from fastapi.responses import RedirectResponse

from app.auth import authenticate, create_session_token, get_session_user, require_user
from app.config import SESSION_COOKIE as COOKIE_NAME
from app.templating import template_response
from app.models import Portal, Role, WORKFLOW_LABELS_STR
from app.storage import (
    list_contracts,
    list_inventory,
    list_invoices,
    list_payments,
    list_rpa_jobs,
    list_workflows,
)

router = APIRouter(tags=["pages"])


@router.get("/")
def index(request: Request):
    user = get_session_user(request)
    if user:
        return RedirectResponse("/dashboard", status_code=303)
    return RedirectResponse("/login", status_code=303)


@router.get("/login")
def login_page(request: Request):
    if get_session_user(request):
        return RedirectResponse("/dashboard", status_code=303)
    return template_response(
        request,
        "login.html",
        {"error": request.query_params.get("error")},
    )


@router.post("/login")
def login_submit(
    request: Request,
    response: Response,
    username: str = Form(...),
    password: str = Form(...),
    portal: str = Form("pwc"),
):
    user = authenticate(username, password)
    if not user:
        return RedirectResponse("/login?error=invalid", status_code=303)
    try:
        portal_enum = Portal(portal)
    except ValueError:
        portal_enum = Portal.PWC

    token = create_session_token(user, portal_enum)
    redirect = RedirectResponse("/dashboard", status_code=303)
    from app.config import IS_PRODUCTION

    redirect.set_cookie(
        COOKIE_NAME,
        token,
        httponly=True,
        samesite="lax",
        secure=IS_PRODUCTION,
    )
    return redirect


@router.get("/logout")
def logout():
    redirect = RedirectResponse("/login", status_code=303)
    redirect.delete_cookie(COOKIE_NAME)
    return redirect


@router.get("/dashboard")
def dashboard(request: Request):
    user = require_user(request)
    stats = {
        "invoices_pending": len([i for i in list_invoices() if i["status"] == "pending_review"]),
        "contracts_pending": len([c for c in list_contracts() if c["status"] == "pending_review"]),
        "payments_ready": len([p for p in list_payments() if p["status"] == "ready_for_upload"]),
        "inventory_pending": len([a for a in list_inventory() if a["status"] == "pending_registration"]),
        "workflows": len(list_workflows()),
        "rpa_jobs": len(list_rpa_jobs()),
    }
    return template_response(
        request,
        "dashboard.html",
        {"user": user, "stats": stats, "workflow_labels": WORKFLOW_LABELS_STR},
    )


@router.get("/admin/workflows")
def admin_workflows_list(request: Request):
    user = require_user(request, roles=[Role.ADMIN])
    workflows = list_workflows()
    return template_response(
        request,
        "admin/workflows.html",
        {"user": user, "workflows": workflows, "workflow_labels": WORKFLOW_LABELS_STR},
    )


@router.get("/admin/workflows/{workflow_id}/designer")
def admin_workflow_designer(request: Request, workflow_id: str):
    user = require_user(request, roles=[Role.ADMIN])
    from app.storage import get_workflow

    workflow = get_workflow(workflow_id)
    if not workflow:
        return RedirectResponse("/admin/workflows", status_code=303)
    return template_response(
        request,
        "admin/workflow_designer.html",
        {"user": user, "workflow": workflow, "workflow_labels": WORKFLOW_LABELS_STR},
    )
