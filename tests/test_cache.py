import pytest
from cache.key_generator import generate_cache_key
from cache.manager import get_cached_response, set_cached_response

# Use a fresh cache for tests by clearing module-level cache
def _clear_cache():
    try:
        from cache import manager as m
        m._cache = None
    except Exception:
        pass


def test_generate_cache_key_deterministic():
    messages = [{"role": "user", "content": "Hello"}]
    k1 = generate_cache_key(messages)
    k2 = generate_cache_key(messages)
    assert k1 == k2


def test_generate_cache_key_different_content():
    k1 = generate_cache_key([{"role": "user", "content": "A"}])
    k2 = generate_cache_key([{"role": "user", "content": "B"}])
    assert k1 != k2


def test_generate_cache_key_includes_model():
    messages = [{"role": "user", "content": "Hi"}]
    k1 = generate_cache_key(messages, model="gpt-4")
    k2 = generate_cache_key(messages, model="gpt-3.5-turbo")
    assert k1 != k2


def test_cache_set_and_get():
    _clear_cache()
    messages = [{"role": "user", "content": "Cache me"}]
    response = {"id": "1", "choices": [{"message": {"content": "cached"}}]}
    set_cached_response(messages, response)
    got = get_cached_response(messages)
    assert got is not None
    assert got["id"] == "1"
    assert got["choices"][0]["message"]["content"] == "cached"


def test_cache_miss():
    _clear_cache()
    got = get_cached_response([{"role": "user", "content": "never set"}])
    assert got is None
