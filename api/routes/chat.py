import time
from fastapi import APIRouter, HTTPException

from database import get_session_factory
from clients import validate_client_id
from conversations import get_or_create_conversation, get_conversation_messages
from storage import log_request, log_response
from cost.calculator import calculate_cost
from router import route_and_call
from api.schemas import ChatCompletionRequest

router = APIRouter()


@router.post("/chat/completions")
async def chat_completions(body: ChatCompletionRequest):
    # 1) Validate client
    if not await validate_client_id(body.client_id):
        raise HTTPException(status_code=403, detail={"error": "Invalid client_id", "message": f"Client '{body.client_id}' not found or inactive", "code": "INVALID_CLIENT"})

    # 2) Resolve conversation_id (create if not provided)
    conversation_id = body.conversation_id
    if not conversation_id:
        conversation_id = await get_or_create_conversation(body.client_id)

    # 3) Load conversation context if we have conversation_id (and it was provided by user)
    messages = [m.model_dump() for m in body.messages]
    cache_key_messages = None  # None = use full messages for cache key
    if body.conversation_id:
        session_factory = get_session_factory()
        async with session_factory() as session:
            past = await get_conversation_messages(session, body.conversation_id)
            if past:
                messages = past + [{"role": "user", "content": body.messages[-1].content}]
                # Key cache on current turn only so same question hits cache even with conversation_id
                cache_key_messages = [{"role": body.messages[-1].role, "content": body.messages[-1].content}]

    # 4) Route and call
    start = time.perf_counter()
    try:
        response = await route_and_call(
            messages=messages,
            client_id=body.client_id,
            conversation_id=conversation_id,
            model_override=body.model,
            strategy_override=body.strategy,
            cache_key_messages=cache_key_messages,
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    latency_ms = int((time.perf_counter() - start) * 1000)

    # 5) Log request (create request record)
    request_id = await log_request(
        client_id=body.client_id,
        conversation_id=conversation_id,
        messages=messages,
        model_requested=body.model,
        strategy_used=body.strategy,
        complexity_score=response.get("complexity_score"),
        provider=response.get("provider"),
    )

    # 6) Log response (unless from cache we may not have full usage - use from response)
    if not response.get("cached"):
        usage = response.get("usage") or {}
        cost = (response.get("cost") or {}).get("total_cost") or 0.0
        await log_response(
            request_id=request_id,
            content=response.get("choices", [{}])[0].get("message", {}).get("content") or "",
            model_used=response.get("model", ""),
            input_tokens=usage.get("prompt_tokens", 0),
            output_tokens=usage.get("completion_tokens", 0),
            cost=cost,
            latency_ms=latency_ms,
        )

    return response
