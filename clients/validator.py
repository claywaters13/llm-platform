from cachetools import TTLCache

from database import get_session_factory
from clients.storage import get_client

# Cache valid client_ids for 60 seconds to reduce DB load
_valid_client_cache: TTLCache = TTLCache(maxsize=1000, ttl=60)


async def validate_client_id(client_id: str) -> bool:
    if not client_id:
        return False
    cache_key = client_id
    if cache_key in _valid_client_cache:
        return _valid_client_cache[cache_key]
    session_factory = get_session_factory()
    async with session_factory() as session:
        client = await get_client(session, client_id)
        is_valid = client is not None and client.status == "active"
    _valid_client_cache[cache_key] = is_valid
    return is_valid
