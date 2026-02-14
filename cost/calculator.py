from config.pricing import get_model_pricing


def calculate_cost(
    provider: str,
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> float:
    pricing = get_model_pricing(provider, model)
    if not pricing:
        return 0.0
    input_per_1k = (input_tokens / 1000.0) * pricing.get("input", 0)
    output_per_1k = (output_tokens / 1000.0) * pricing.get("output", 0)
    return round(input_per_1k + output_per_1k, 6)
