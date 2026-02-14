import re

# Approximate: 1 token ~ 4 chars for English
CHARS_PER_TOKEN = 4
COMPLEX_KEYWORDS = [
    "analyze", "analysis", "compare", "comparison", "evaluate", "explain in detail",
    "comprehensive", "detailed", "step by step", "reasoning", "critically",
    "implications", "relationship", "framework", "methodology",
]
SIMPLE_KEYWORDS = ["what is", "who is", "when did", "yes", "no", "translate"]


def get_complexity(messages: list[dict]) -> str:
    """Return 'simple', 'moderate', or 'complex' based on request content."""
    if not messages:
        return "simple"
    total_chars = 0
    last_content = ""
    for m in messages or []:
        if isinstance(m, dict):
            c = m.get("content") or ""
            total_chars += len(c)
            if m.get("role") == "user":
                last_content = c
    approx_tokens = total_chars // CHARS_PER_TOKEN
    last_lower = last_content.lower()
    if approx_tokens > 500:
        return "complex"
    if approx_tokens > 100:
        for k in COMPLEX_KEYWORDS:
            if k in last_lower:
                return "complex"
        return "moderate"
    for k in SIMPLE_KEYWORDS:
        if k in last_lower:
            return "simple"
    for k in COMPLEX_KEYWORDS:
        if k in last_lower:
            return "moderate"
    return "simple"
