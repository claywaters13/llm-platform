import pytest
from unittest.mock import patch, AsyncMock
from tests.conftest import clear_client_cache
from database import init_db, get_session_factory
from clients.storage import create_client


@pytest.fixture
async def registered_client():
    import uuid
    cid = f"api_test_{uuid.uuid4().hex[:12]}"
    await init_db()
    factory = get_session_factory()
    async with factory() as session:
        await create_client(session, cid, name="API Test")
    clear_client_cache()
    yield cid


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


@pytest.mark.asyncio
async def test_list_models(client):
    response = await client.get("/v1/models")
    assert response.status_code == 200
    data = response.json()
    assert "data" in data
    assert isinstance(data["data"], list)


@pytest.mark.asyncio
async def test_list_strategies(client):
    response = await client.get("/v1/strategies")
    assert response.status_code == 200
    data = response.json()
    assert "strategies" in data
    assert "adaptive" in data["strategies"]


@pytest.mark.asyncio
async def test_register_client(client):
    import uuid
    cid = f"new_reg_{uuid.uuid4().hex[:12]}"
    response = await client.post(
        "/v1/clients",
        json={"client_id": cid, "name": "New Client"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["client_id"] == cid
    assert data["status"] == "active"


@pytest.mark.asyncio
async def test_register_client_duplicate(client):
    import uuid
    cid = f"dup_client_{uuid.uuid4().hex[:12]}"
    await client.post("/v1/clients", json={"client_id": cid, "name": "Dup"})
    response = await client.post("/v1/clients", json={"client_id": cid, "name": "Dup2"})
    assert response.status_code == 400


@pytest.mark.asyncio
async def test_chat_completion_invalid_client(client):
    response = await client.post(
        "/v1/chat/completions",
        json={
            "client_id": "nonexistent_client",
            "messages": [{"role": "user", "content": "Hi"}],
        },
    )
    assert response.status_code == 403
    data = response.json()
    assert "detail" in data
    assert "INVALID_CLIENT" in str(data["detail"])


@pytest.mark.asyncio
async def test_chat_completion_success_returns_conversation_id(client, registered_client):
    mock_response = {
        "id": "chatcmpl-123",
        "model": "gpt-3.5-turbo",
        "choices": [{"message": {"role": "assistant", "content": "Hi there!"}}],
        "usage": {"prompt_tokens": 5, "completion_tokens": 3, "total_tokens": 8},
        "conversation_id": "conv_new",
        "cached": False,
        "cache_hit": False,
        "complexity_score": "simple",
        "strategy_used": "adaptive",
        "provider": "openai",
        "cost": {"total_cost": 0.00001, "currency": "USD"},
    }
    with patch("api.routes.chat.route_and_call", new_callable=AsyncMock, return_value=mock_response):
        response = await client.post(
            "/v1/chat/completions",
            json={
                "client_id": registered_client,
                "messages": [{"role": "user", "content": "Hello"}],
            },
        )
    assert response.status_code == 200
    data = response.json()
    assert data["conversation_id"] is not None
    assert data["choices"][0]["message"]["content"] == "Hi there!"


@pytest.mark.asyncio
async def test_costs_overview(client):
    response = await client.get("/v1/costs")
    assert response.status_code == 200
    data = response.json()
    assert "total_cost" in data
    assert "request_count" in data


@pytest.mark.asyncio
async def test_dashboard_index(client):
    response = await client.get("/v1/dashboard")
    assert response.status_code == 200
    assert "text/html" in response.headers.get("content-type", "")
    assert b"Dashboard" in response.content or b"dashboard" in response.content.lower()


@pytest.mark.asyncio
async def test_chat_completion_same_request_returns_cache_hit_on_second_call(client, registered_client):
    """Send the same chat request twice without conversation_id; second response must be a cache hit."""
    from unittest.mock import MagicMock

    mock_response = {
        "id": "chatcmpl-cached",
        "model": "gpt-3.5-turbo",
        "choices": [
            {"index": 0, "message": {"role": "assistant", "content": "Apples are red."}, "finish_reason": "stop"}
        ],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }
    mock_provider = MagicMock()
    mock_provider.chat_completion = AsyncMock(return_value=mock_response)

    with patch("router.router.get_provider", return_value=mock_provider):
        body = {
            "client_id": registered_client,
            "messages": [{"role": "user", "content": "what color are apples?"}],
        }
        # First request: should call provider and store in cache
        r1 = await client.post("/v1/chat/completions", json=body)
        assert r1.status_code == 200
        data1 = r1.json()
        assert data1.get("cached") is False
        assert data1.get("cache_hit") is False
        assert data1["choices"][0]["message"]["content"] == "Apples are red."

        # Second request: same body, no conversation_id — must be served from cache
        r2 = await client.post("/v1/chat/completions", json=body)
        assert r2.status_code == 200
        data2 = r2.json()
        assert data2.get("cached") is True, "Second response should be from cache"
        assert data2.get("cache_hit") is True, "Second response should have cache_hit=True"
        assert data2["choices"][0]["message"]["content"] == "Apples are red."

        # Provider should have been called only once (second request served from cache)
        assert mock_provider.chat_completion.call_count == 1
