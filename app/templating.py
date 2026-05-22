from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.config import TEMPLATES_DIR

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


def template_response(request: Request, name: str, context: dict | None = None):
    return templates.TemplateResponse(request, name, context or {})
