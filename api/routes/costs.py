from datetime import datetime
from fastapi import APIRouter, Query
from database import get_session_factory
from cost import get_cost_overview, get_cost_by_client

router = APIRouter()


@router.get("")
async def costs_list(
    client_id: str | None = Query(None),
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        if client_id:
            by_client = await get_cost_by_client(session, date_from=df, date_to=dt)
            for row in by_client:
                if row["client_id"] == client_id:
                    return row
            return {"client_id": client_id, "total_cost": 0, "request_count": 0}
        overview = await get_cost_overview(session, date_from=df, date_to=dt)
        return overview


@router.get("/by-client")
async def costs_by_client(
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        rows = await get_cost_by_client(session, date_from=df, date_to=dt)
        return {"data": rows}


@router.get("/{client_id}")
async def costs_for_client(
    client_id: str,
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        df = datetime.fromisoformat(date_from.replace("Z", "+00:00")) if date_from else None
        dt = datetime.fromisoformat(date_to.replace("Z", "+00:00")) if date_to else None
        by_client = await get_cost_by_client(session, date_from=df, date_to=dt)
        for row in by_client:
            if row["client_id"] == client_id:
                return row
        return {"client_id": client_id, "total_cost": 0, "request_count": 0}
