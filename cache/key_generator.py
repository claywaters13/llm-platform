import json
import hashlib


def generate_cache_key(messages: list, model: str | None = None, temperature: float | None = None, max_tokens: int | None = None) -> str:
    """Generate a deterministic cache key from request parameters."""
    payload = {
        "messages": _normalize_messages(messages),
        "model": model or "",
        "temperature": temperature if temperature is not None else 0.7,
        "max_tokens": max_tokens if max_tokens is not None else 0,
    }
    s = json.dumps(payload, sort_keys=True)
    return hashlib.sha256(s.encode()).hexdigest()


def _normalize_messages(messages: list) -> list:
    out = []
    for m in messages or []:
        if isinstance(m, dict):
            out.append({"role": (m.get("role") or "").strip(), "content": (m.get("content") or "").strip()})
        else:
            out.append(str(m))
    return out
