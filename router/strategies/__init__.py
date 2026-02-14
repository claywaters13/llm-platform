from router.strategies.adaptive import select_model_adaptive

STRATEGIES = {
    "adaptive": select_model_adaptive,
    "cost_optimized": lambda complexity, models: models[0] if models else None,  # first = cheapest
    "quality_first": lambda complexity, models: models[-1] if models else None,  # last = best
}


def select_model(strategy: str, complexity: str, available_models: list[dict]) -> dict | None:
    fn = STRATEGIES.get(strategy) or STRATEGIES["adaptive"]
    return fn(complexity, available_models)
