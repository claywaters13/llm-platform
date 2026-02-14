from datetime import datetime
from fastapi import APIRouter, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pathlib import Path

from database import get_session_factory
from cost import get_cost_overview, get_cost_by_client, get_cost_by_conversation, get_cost_by_request

router = APIRouter()
templates_dir = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir))


@router.get("", response_class=HTMLResponse)
async def dashboard_index(request: Request):
    return templates.TemplateResponse("dashboard/index.html", {"request": request})


@router.get("/costs", response_class=HTMLResponse)
async def dashboard_costs(
    request: Request,
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        overview = await get_cost_overview(session, date_from=df, date_to=dt)
    return templates.TemplateResponse(
        "dashboard/costs_overview.html",
        {"request": request, "overview": overview, "date_from": date_from, "date_to": date_to},
    )


@router.get("/costs/by-client", response_class=HTMLResponse)
async def dashboard_costs_by_client(
    request: Request,
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        rows = await get_cost_by_client(session, date_from=df, date_to=dt)
    return templates.TemplateResponse(
        "dashboard/costs_by_client.html",
        {"request": request, "rows": rows, "date_from": date_from, "date_to": date_to},
    )


@router.get("/costs/by-conversation", response_class=HTMLResponse)
async def dashboard_costs_by_conversation(
    request: Request,
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        rows = await get_cost_by_conversation(session, date_from=df, date_to=dt)
    return templates.TemplateResponse(
        "dashboard/costs_by_conversation.html",
        {"request": request, "rows": rows, "date_from": date_from, "date_to": date_to},
    )


@router.get("/costs/by-request", response_class=HTMLResponse)
async def dashboard_costs_by_request(
    request: Request,
    client_id: str | None = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0, ge=0),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        rows = await get_cost_by_request(session, limit=limit, offset=offset, client_id=client_id)
    return templates.TemplateResponse(
        "dashboard/costs_by_request.html",
        {"request": request, "rows": rows, "client_id": client_id, "limit": limit, "offset": offset},
    )
