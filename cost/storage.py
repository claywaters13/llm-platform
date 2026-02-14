from datetime import datetime
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import LLMRequest, LLMResponse, Client, Conversation


async def get_cost_overview(
    session: AsyncSession,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> dict:
    q = select(func.coalesce(func.sum(LLMResponse.cost), 0).label("total_cost"), func.count(LLMResponse.response_id).label("request_count"))
    q = q.select_from(LLMResponse)
    if date_from:
        q = q.where(LLMResponse.timestamp >= date_from)
    if date_to:
        q = q.where(LLMResponse.timestamp <= date_to)
    row = (await session.execute(q)).one()
    by_model_q = (
        select(LLMResponse.model_used, func.sum(LLMResponse.cost).label("total_cost"), func.count(LLMResponse.response_id).label("request_count"))
        .where(LLMResponse.model_used.isnot(None))
        .group_by(LLMResponse.model_used)
    )
    if date_from:
        by_model_q = by_model_q.where(LLMResponse.timestamp >= date_from)
    if date_to:
        by_model_q = by_model_q.where(LLMResponse.timestamp <= date_to)
    by_model = (await session.execute(by_model_q)).all()
    return {
        "total_cost": float(row.total_cost),
        "request_count": row.request_count,
        "by_model": [{"model": r.model_used, "total_cost": float(r.total_cost), "request_count": r.request_count} for r in by_model],
    }


async def get_cost_by_client(
    session: AsyncSession,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> list[dict]:
    q = (
        select(
            LLMRequest.client_id,
            Client.name.label("client_name"),
            func.coalesce(func.sum(LLMResponse.cost), 0).label("total_cost"),
            func.count(LLMResponse.response_id).label("request_count"),
        )
        .select_from(LLMRequest)
        .join(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .outerjoin(Client, LLMRequest.client_id == Client.client_id)
    )
    if date_from:
        q = q.where(LLMResponse.timestamp >= date_from)
    if date_to:
        q = q.where(LLMResponse.timestamp <= date_to)
    q = q.group_by(LLMRequest.client_id, Client.name)
    rows = (await session.execute(q)).all()
    return [
        {
            "client_id": r.client_id,
            "client_name": r.client_name,
            "total_cost": float(r.total_cost),
            "request_count": r.request_count,
        }
        for r in rows
    ]


async def get_cost_by_conversation(
    session: AsyncSession,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
) -> list[dict]:
    q = (
        select(
            LLMRequest.conversation_id,
            LLMRequest.client_id,
            func.coalesce(func.sum(LLMResponse.cost), 0).label("total_cost"),
            func.count(LLMResponse.response_id).label("request_count"),
        )
        .select_from(LLMRequest)
        .join(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .where(LLMRequest.conversation_id.isnot(None))
    )
    if date_from:
        q = q.where(LLMResponse.timestamp >= date_from)
    if date_to:
        q = q.where(LLMResponse.timestamp <= date_to)
    q = q.group_by(LLMRequest.conversation_id, LLMRequest.client_id)
    rows = (await session.execute(q)).all()
    return [
        {
            "conversation_id": r.conversation_id,
            "client_id": r.client_id,
            "total_cost": float(r.total_cost),
            "request_count": r.request_count,
        }
        for r in rows
    ]


async def get_cost_by_request(
    session: AsyncSession,
    limit: int = 100,
    offset: int = 0,
    client_id: str | None = None,
    conversation_id: str | None = None,
) -> list[dict]:
    q = (
        select(
            LLMRequest.request_id,
            LLMRequest.client_id,
            LLMRequest.conversation_id,
            LLMRequest.timestamp,
            LLMResponse.model_used,
            LLMResponse.cost,
        )
        .select_from(LLMRequest)
        .join(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .order_by(LLMRequest.timestamp.desc())
        .limit(limit)
        .offset(offset)
    )
    if client_id:
        q = q.where(LLMRequest.client_id == client_id)
    if conversation_id:
        q = q.where(LLMRequest.conversation_id == conversation_id)
    rows = (await session.execute(q)).all()
    return [
        {
            "request_id": r.request_id,
            "client_id": r.client_id,
            "conversation_id": r.conversation_id,
            "timestamp": r.timestamp.isoformat() if r.timestamp else None,
            "model_used": r.model_used,
            "cost": float(r.cost) if r.cost is not None else 0.0,
        }
        for r in rows
    ]
