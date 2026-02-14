import json
import logging
import time
from pathlib import Path

from cachetools import TTLCache
from config import get_settings

from cache.key_generator import generate_cache_key

logger = logging.getLogger(__name__)
_cache: TTLCache | None = None


def _get_memory_cache() -> TTLCache:
    global _cache
    if _cache is None:
        s = get_settings()
        _cache = TTLCache(maxsize=s.cache_max_size, ttl=s.cache_ttl_seconds)
    return _cache


def _file_cache_path(key: str) -> Path:
    s = get_settings()
    base = Path(s.cache_file_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    return base / f"{key}.json"


def _file_cache_get(key: str) -> dict | None:
    s = get_settings()
    path = _file_cache_path(key)
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        stored_at = data.get("stored_at", 0)
        if time.time() - stored_at > s.cache_ttl_seconds:
            path.unlink(missing_ok=True)
            return None
        return data.get("response")
    except (json.JSONDecodeError, OSError):
        path.unlink(missing_ok=True)
        return None


def _file_cache_set(key: str, response: dict) -> None:
    path = _file_cache_path(key)
    payload = {"stored_at": time.time(), "response": response}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def get_cached_response(messages: list, model: str | None = None, **kwargs) -> dict | None:
    key = generate_cache_key(messages, model=model, **kwargs)
    backend = get_settings().cache_backend
    print(f"[CACHE] lookup key={key[:16]}... backend={backend}", flush=True)
    if backend == "file":
        result = _file_cache_get(key)
    else:
        result = _get_memory_cache().get(key)
    print(f"[CACHE] lookup hit={result is not None}", flush=True)
    return result


def set_cached_response(messages: list, response: dict, model: str | None = None, **kwargs) -> None:
    key = generate_cache_key(messages, model=model, **kwargs)
    backend = get_settings().cache_backend
    print(f"[CACHE] store key={key[:16]}... backend={backend}", flush=True)
    if backend == "file":
        _file_cache_set(key, response)
    else:
        _get_memory_cache()[key] = response
    print(f"[CACHE] store done", flush=True)
