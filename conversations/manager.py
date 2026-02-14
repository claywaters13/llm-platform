import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session_factory
from database.models import Conversation, LLMRequest, LLMResponse


async def get_or_create_conversation(client_id: str) -> str:
    """Create a new conversation for the client. Returns conversation_id."""
    session_factory = get_session_factory()
    conversation_id = f"conv_{uuid.uuid4().hex[:16]}"
    async with session_factory() as session:
        conv = Conversation(
            conversation_id=conversation_id,
            client_id=client_id,
        )
        session.add(conv)
        await session.commit()
    return conversation_id


async def get_conversation_messages(session: AsyncSession, conversation_id: str, max_tokens: int = 4000) -> list[dict]:
    """Retrieve past messages for a conversation, ordered by time. Returns list of {role, content}."""
    result = await session.execute(
        select(LLMRequest, LLMResponse)
        .join(LLMResponse, LLMRequest.request_id == LLMResponse.request_id)
        .where(LLMRequest.conversation_id == conversation_id)
        .order_by(LLMRequest.timestamp.asc())
    )
    rows = result.all()
    messages = []
    total_chars = 0
    approx_tokens_per_char = 0.25
    for req, resp in rows:
        for msg in (req.messages or []):
            if isinstance(msg, dict) and "role" in msg and "content" in msg:
                messages.append({"role": msg["role"], "content": msg["content"]})
                total_chars += len(str(msg.get("content", "")))
        if resp and resp.content:
            messages.append({"role": "assistant", "content": resp.content})
            total_chars += len(resp.content)
        if total_chars * approx_tokens_per_char > max_tokens:
            break
    return messages


async def add_message_to_conversation(request_id: str, conversation_id: str) -> None:
    """Link a request to a conversation (request already has conversation_id set when created)."""
    # Request is already stored with conversation_id; we just update conversation.updated_at
    session_factory = get_session_factory()
    async with session_factory() as session:
        result = await session.execute(select(Conversation).where(Conversation.conversation_id == conversation_id))
        conv = result.scalars().one_or_none()
        if conv:
            conv.updated_at = datetime.utcnow()
            await session.commit()
