import time
from cost.calculator import calculate_cost
from cache.manager import get_cached_response, set_cached_response
from providers.registry import get_provider, list_models
from router.complexity import get_complexity
from router.strategies import select_model

# Model tier for adaptive: cheapest to most capable (provider, model)
# Using current OpenAI model IDs: gpt-3.5-turbo, gpt-4o-mini, gpt-4o
MODEL_TIERS = [
    {"provider": "openai", "model": "gpt-3.5-turbo"},
    {"provider": "openai", "model": "gpt-4o-mini"},
    {"provider": "openai", "model": "gpt-4o"},
]


async def route_and_call(
    messages: list[dict],
    client_id: str,
    conversation_id: str | None,
    model_override: str | None = None,
    strategy_override: str | None = None,
    cache_key_messages: list[dict] | None = None,
) -> dict:
    # 1) Resolve model first so cache lookup and store use the same key
    complexity_score = get_complexity(messages)
    if model_override:
        provider, model = _resolve_model(model_override)
        strategy_used = "model_override"
    else:
        strategy = strategy_override or "adaptive"
        available = MODEL_TIERS
        selected = select_model(strategy, complexity_score, available)
        if not selected:
            selected = MODEL_TIERS[0]
        provider = selected["provider"]
        model = selected["model"]
        strategy_used = strategy

    # Use current-turn messages for cache key when provided (so same question hits cache with conversation_id)
    key_messages = cache_key_messages if cache_key_messages is not None else messages

    # 2) Cache lookup (same model value used when storing)
    cached = get_cached_response(key_messages, model=model)
    if cached is not None:
        return {**cached, "cached": True, "cache_hit": True}

    # 3) Call provider
    prov = get_provider(provider)
    if not prov:
        raise ValueError(f"Provider not found: {provider}")
    start = time.perf_counter()
    response = await prov.chat_completion(messages=messages, model=model)
    latency_ms = int((time.perf_counter() - start) * 1000)

    usage = response.get("usage") or {}
    input_tokens = usage.get("prompt_tokens", 0)
    output_tokens = usage.get("completion_tokens", 0)
    cost = calculate_cost(provider, model, input_tokens, output_tokens)

    # 4) Cache store (same key_messages as lookup)
    set_cached_response(key_messages, response, model=model)

    # 5) Build response with router metadata
    out = {
        **response,
        "conversation_id": conversation_id,
        "cached": False,
        "cache_hit": False,
        "complexity_score": complexity_score,
        "strategy_used": strategy_used,
        "provider": provider,
        "cost": {"total_cost": cost, "currency": "USD"},
    }
    return out


# Map deprecated OpenAI model IDs to current API model IDs
_MODEL_ALIASES = {
    "gpt-4": "gpt-4o",
    "gpt-4-turbo": "gpt-4o",
    "gpt-4-turbo-preview": "gpt-4o",
}


def _resolve_model(model: str) -> tuple[str, str]:
    """Map model string to (provider, model). Translates deprecated IDs to current ones."""
    canonical = _MODEL_ALIASES.get(model.strip().lower(), model)
    if "gpt-3.5" in canonical or "gpt-4o" in canonical or "gpt-4" in canonical:
        return "openai", canonical
    return "openai", canonical
