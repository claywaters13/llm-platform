def select_model_adaptive(complexity: str, available_models: list[dict]) -> dict | None:
    """Select model based on complexity. available_models should be sorted by cost (cheapest first)."""
    if not available_models:
        return None
    if complexity == "complex":
        return available_models[-1]
    if complexity == "moderate":
        mid = len(available_models) // 2
        return available_models[mid]
    return available_models[0]
