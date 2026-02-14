import pytest
from router.strategies import select_model, STRATEGIES

MODELS = [
    {"provider": "openai", "model": "gpt-3.5-turbo"},
    {"provider": "openai", "model": "gpt-4o-mini"},
    {"provider": "openai", "model": "gpt-4o"},
]


def test_select_model_adaptive_simple():
    selected = select_model("adaptive", "simple", MODELS)
    assert selected["model"] == "gpt-3.5-turbo"


def test_select_model_adaptive_complex():
    selected = select_model("adaptive", "complex", MODELS)
    assert selected["model"] == "gpt-4o"


def test_select_model_adaptive_moderate():
    selected = select_model("adaptive", "moderate", MODELS)
    assert selected["model"] == "gpt-4o-mini"


def test_select_model_cost_optimized():
    selected = select_model("cost_optimized", "complex", MODELS)
    assert selected["model"] == "gpt-3.5-turbo"


def test_select_model_quality_first():
    selected = select_model("quality_first", "simple", MODELS)
    assert selected["model"] == "gpt-4o"


def test_select_model_unknown_falls_back_to_adaptive():
    selected = select_model("unknown_strategy", "simple", MODELS)
    assert selected is not None
    assert selected["model"] in ("gpt-3.5-turbo", "gpt-4o-mini", "gpt-4o")


def test_select_model_empty_list():
    selected = select_model("adaptive", "simple", [])
    assert selected is None
