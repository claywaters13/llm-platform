from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session_factory
from database.models import LLMRequest, LLMResponse


async def store_request_response(
    request_id: str,
    client_id: str,
    conversation_id: str | None,
    messages: list,
    model_requested: str | None = None,
    strategy_used: str | None = None,
    complexity_score: str | None = None,
    provider: str | None = None,
    metadata: dict | None = None,
) -> None:
    session_factory = get_session_factory()
    async with session_factory() as session:
        req = LLMRequest(
            request_id=request_id,
            client_id=client_id,
            conversation_id=conversation_id,
            messages=messages,
            model_requested=model_requested,
            strategy_used=strategy_used,
            complexity_score=complexity_score,
            provider=provider,
            metadata_col=metadata,
        )
        session.add(req)
        await session.commit()


async def get_request_by_id(session: AsyncSession, request_id: str) -> dict | None:
    result = await session.execute(
        select(LLMRequest, LLMResponse)
        .outerjoin(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .where(LLMRequest.request_id == request_id)
    )
    row = result.one_or_none()
    if not row:
        return None
    req, resp = row
    return {
        "request_id": req.request_id,
        "client_id": req.client_id,
        "conversation_id": req.conversation_id,
        "messages": req.messages,
        "model_requested": req.model_requested,
        "strategy_used": req.strategy_used,
        "complexity_score": req.complexity_score,
        "provider": req.provider,
        "timestamp": req.timestamp.isoformat() if req.timestamp else None,
        "response": {
            "content": resp.content,
            "model_used": resp.model_used,
            "input_tokens": resp.input_tokens,
            "output_tokens": resp.output_tokens,
            "cost": float(resp.cost) if resp and resp.cost is not None else 0,
            "latency_ms": resp.latency_ms,
            "timestamp": resp.timestamp.isoformat() if resp and resp.timestamp else None,
        }
        if resp
        else None,
    }


async def list_requests(
    session: AsyncSession,
    client_id: str | None = None,
    conversation_id: str | None = None,
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    q = (
        select(LLMRequest, LLMResponse)
        .outerjoin(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .order_by(LLMRequest.timestamp.desc())
        .limit(limit)
        .offset(offset)
    )
    if client_id:
        q = q.where(LLMRequest.client_id == client_id)
    if conversation_id:
        q = q.where(LLMRequest.conversation_id == conversation_id)
    result = await session.execute(q)
    rows = result.all()
    return [
        {
            "request_id": req.request_id,
            "client_id": req.client_id,
            "conversation_id": req.conversation_id,
            "timestamp": req.timestamp.isoformat() if req.timestamp else None,
            "model_used": resp.model_used if resp else None,
            "cost": float(resp.cost) if resp and resp.cost is not None else 0,
        }
        for req, resp in rows
    ]
