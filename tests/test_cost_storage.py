import uuid
import pytest
from database import init_db, get_session_factory
from database.models import Client, Conversation, LLMRequest, LLMResponse
from cost.storage import get_cost_overview, get_cost_by_client, get_cost_by_conversation, get_cost_by_request


def _unique_id():
    return uuid.uuid4().hex[:12]


@pytest.fixture
async def session_with_data():
    await init_db()
    factory = get_session_factory()
    client_id = f"cost_test_{_unique_id()}"
    conv_id = f"conv_cost_{_unique_id()}"
    req_id = f"req_cost_{_unique_id()}"
    resp_id = f"resp_cost_{_unique_id()}"
    async with factory() as session:
        c = Client(client_id=client_id, name="Cost Test", status="active")
        session.add(c)
        conv = Conversation(conversation_id=conv_id, client_id=client_id)
        session.add(conv)
        await session.commit()
        req = LLMRequest(
            request_id=req_id,
            client_id=client_id,
            conversation_id=conv_id,
            messages=[{"role": "user", "content": "hi"}],
            provider="openai",
        )
        session.add(req)
        resp = LLMResponse(
            response_id=resp_id,
            request_id=req_id,
            content="hello",
            model_used="gpt-3.5-turbo",
            input_tokens=10,
            output_tokens=5,
            cost=0.000025,
        )
        session.add(resp)
        await session.commit()
        yield session, {"client_id": client_id, "conversation_id": conv_id, "request_id": req_id}


@pytest.mark.asyncio
async def test_get_cost_overview(session_with_data):
    session, keys = session_with_data
    overview = await get_cost_overview(session)
    assert overview["total_cost"] >= 0.000025
    assert overview["request_count"] >= 1
    assert "by_model" in overview


@pytest.mark.asyncio
async def test_get_cost_by_client(session_with_data):
    session, keys = session_with_data
    rows = await get_cost_by_client(session)
    assert isinstance(rows, list)
    client_row = next((r for r in rows if r["client_id"] == keys["client_id"]), None)
    assert client_row is not None
    assert client_row["total_cost"] >= 0.000025
    assert client_row["request_count"] >= 1


@pytest.mark.asyncio
async def test_get_cost_by_conversation(session_with_data):
    session, keys = session_with_data
    rows = await get_cost_by_conversation(session)
    assert isinstance(rows, list)
    conv_row = next((r for r in rows if r["conversation_id"] == keys["conversation_id"]), None)
    assert conv_row is not None
    assert conv_row["total_cost"] >= 0.000025


@pytest.mark.asyncio
async def test_get_cost_by_request(session_with_data):
    session, keys = session_with_data
    rows = await get_cost_by_request(session, limit=10)
    assert isinstance(rows, list)
    req_row = next((r for r in rows if r["request_id"] == keys["request_id"]), None)
    assert req_row is not None
    assert req_row["cost"] == 0.000025
    assert req_row["model_used"] == "gpt-3.5-turbo"
