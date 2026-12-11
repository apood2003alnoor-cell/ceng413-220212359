"""Shared HTML rendering."""

from datetime import timedelta, timezone
from pathlib import Path

from fastapi import Request
from fastapi.templating import Jinja2Templates
from starlette.responses import HTMLResponse

TEMPLATES = Jinja2Templates(
    directory=str(Path(__file__).parent / "templates")
)

ROLE_MANAGER = "Project Manager"
ROLE_ANALYST = "Business Analyst"
ROLE_QA = "QA Analyst"

TURKEY_TIMEZONE = timezone(timedelta(hours=3))


def format_datetime(value):
    if value is None:
        return "-"

    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)

    local_time = value.astimezone(TURKEY_TIMEZONE)

    return local_time.strftime(
        "%d %b %Y - %H:%M:%S"
    ) + " (TRT)"


TEMPLATES.env.filters["localtime"] = format_datetime


def page(
    request: Request,
    name: str,
    role: str,
    status_code: int = 200,
    **context
) -> HTMLResponse:

    context["role"] = role

    return TEMPLATES.TemplateResponse(
        request=request,
        name=name,
        context=context,
        status_code=status_code,
    )