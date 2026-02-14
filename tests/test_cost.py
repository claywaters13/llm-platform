import pytest
from cost.calculator import calculate_cost
from config.pricing import MODEL_PRICING


def test_calculate_cost_openai_gpt35():
    cost = calculate_cost("openai", "gpt-3.5-turbo", 1000, 500)
    # 1k input * 0.0015/1k = 0.0015, 0.5k output * 0.002/1k = 0.001
    assert cost == round(0.0015 + 0.001, 6)
    assert cost > 0


def test_calculate_cost_openai_gpt4():
    cost = calculate_cost("openai", "gpt-4", 1000, 500)
    assert cost > 0
    assert cost > 0.01


def test_calculate_cost_unknown_model_returns_zero():
    cost = calculate_cost("openai", "unknown-model-xyz", 100, 50)
    assert cost == 0.0


def test_calculate_cost_zero_tokens():
    cost = calculate_cost("openai", "gpt-3.5-turbo", 0, 0)
    assert cost == 0.0
