# Cost per 1K tokens (input, output) in USD
# Current OpenAI models: gpt-3.5-turbo, gpt-4o-mini, gpt-4o
MODEL_PRICING = {
    "openai": {
        "gpt-4o": {"input": 0.0025, "output": 0.01},
        "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
        "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        # Legacy (for model_override if needed)
        "gpt-4": {"input": 0.03, "output": 0.06},
        "gpt-4-turbo": {"input": 0.01, "output": 0.03},
    },
    "anthropic": {
        "claude-3-opus-20240229": {"input": 0.015, "output": 0.075},
        "claude-3-sonnet-20240229": {"input": 0.003, "output": 0.015},
        "claude-3-haiku-20240307": {"input": 0.00025, "output": 0.00125},
    },
}


def get_model_pricing(provider: str, model: str) -> dict | None:
    provider_pricing = MODEL_PRICING.get(provider, {})
    # Exact match first (e.g. gpt-4 vs gpt-4o)
    if model in provider_pricing:
        return provider_pricing[model]
    for key, value in provider_pricing.items():
        if key in model or model in key:
            return value
    return None
