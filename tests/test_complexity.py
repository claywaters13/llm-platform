import pytest
from router.complexity import get_complexity


def test_complexity_simple_short():
    messages = [{"role": "user", "content": "What is the capital of France?"}]
    assert get_complexity(messages) == "simple"


def test_complexity_simple_what_is():
    messages = [{"role": "user", "content": "What is 2+2?"}]
    assert get_complexity(messages) == "simple"


def test_complexity_complex_analyze():
    # Long enough (~125+ tokens) so that complex keywords yield "complex"
    content = "Analyze the implications of this framework and provide a comprehensive comparison. " + ("x" * 500)
    messages = [{"role": "user", "content": content}]
    assert get_complexity(messages) == "complex"


def test_complexity_complex_long():
    long_content = "x" * 2500  # ~625 tokens
    messages = [{"role": "user", "content": long_content}]
    assert get_complexity(messages) == "complex"


def test_complexity_moderate_length():
    content = "x" * 500  # ~125 tokens, no complex keywords
    messages = [{"role": "user", "content": content}]
    assert get_complexity(messages) in ("moderate", "complex")


def test_complexity_empty_messages():
    assert get_complexity([]) == "simple"
