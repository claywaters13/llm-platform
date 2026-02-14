import uuid
from datetime import datetime

from database import get_session_factory
from database.models import LLMRequest, LLMResponse
from storage.storage import store_request_response


async def log_request(
    client_id: str,
    conversation_id: str | None,
    messages: list,
    model_requested: str | None,
    strategy_used: str | None,
    complexity_score: str | None,
    provider: str | None,
    metadata: dict | None = None,
) -> str:
    request_id = f"req_{uuid.uuid4().hex[:24]}"
    await store_request_response(
        request_id=request_id,
        client_id=client_id,
        conversation_id=conversation_id,
        messages=messages,
        model_requested=model_requested,
        strategy_used=strategy_used,
        complexity_score=complexity_score,
        provider=provider,
        metadata=metadata,
    )
    return request_id


async def log_response(
    request_id: str,
    content: str,
    model_used: str,
    input_tokens: int,
    output_tokens: int,
    cost: float,
    latency_ms: int | None = None,
) -> None:
    session_factory = get_session_factory()
    async with session_factory() as session:
        response = LLMResponse(
            response_id=f"resp_{uuid.uuid4().hex[:24]}",
            request_id=request_id,
            content=content,
            model_used=model_used,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost=cost,
            latency_ms=latency_ms,
        )
        session.add(response)
        await session.commit()
