import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from router import route_and_call
from router.complexity import get_complexity


@pytest.fixture
def mock_provider_response():
    return {
        "id": "chatcmpl-test",
        "model": "gpt-3.5-turbo",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": "Hello back"}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
    }


@pytest.mark.asyncio
async def test_route_and_call_returns_response_with_metadata(mock_provider_response):
    mock_provider = MagicMock()
    mock_provider.chat_completion = AsyncMock(return_value=mock_provider_response)
    with patch("router.router.get_provider", return_value=mock_provider):
        response = await route_and_call(
            messages=[{"role": "user", "content": "Hello"}],
            client_id="test_client",
            conversation_id="conv_1",
        )
    assert response["id"] == "chatcmpl-test"
    assert "conversation_id" in response
    assert response["conversation_id"] == "conv_1"
    assert response.get("cached") is False
    assert "complexity_score" in response
    assert "strategy_used" in response
    assert "provider" in response
    assert "cost" in response
    assert response["choices"][0]["message"]["content"] == "Hello back"


@pytest.mark.asyncio
async def test_route_and_call_uses_model_override(mock_provider_response):
    mock_provider = MagicMock()
    mock_provider.chat_completion = AsyncMock(return_value=mock_provider_response)
    with patch("router.router.get_provider", return_value=mock_provider):
        response = await route_and_call(
            messages=[{"role": "user", "content": "Hi"}],
            client_id="test",
            conversation_id=None,
            model_override="gpt-4",
        )
    assert response.get("strategy_used") == "model_override"
    mock_provider.chat_completion.assert_called_once()
    call_kwargs = mock_provider.chat_completion.call_args[1]
    # gpt-4 is aliased to gpt-4o for the provider call
    assert call_kwargs["model"] == "gpt-4o"


@pytest.mark.asyncio
async def test_route_and_call_cache_hit(mock_provider_response):
    with patch("router.router.get_cached_response", return_value={**mock_provider_response, "choices": mock_provider_response["choices"]}):
        response = await route_and_call(
            messages=[{"role": "user", "content": "Cached question"}],
            client_id="test",
            conversation_id=None,
        )
    assert response.get("cached") is True
    assert response.get("cache_hit") is True
