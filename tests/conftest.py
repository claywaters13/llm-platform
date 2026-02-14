"""
Pytest configuration and fixtures.
Set DATABASE_URL before any application imports so tests use a test database.
"""
import os
import asyncio

# Use test DB before any app import that reads settings
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///./test_llm_routing.db"

import pytest
from httpx import ASGITransport, AsyncClient

from database import init_db, get_session_factory
from api.main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def db_session():
    """Ensure DB is initialized and yield a session. Caller is responsible for cleanup."""
    await init_db()
    factory = get_session_factory()
    async with factory() as session:
        yield session


@pytest.fixture
async def client():
    """Async HTTP client for the FastAPI app. Lifespan runs so DB is inited."""
    await init_db()
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


def clear_client_cache():
    """Clear the client validator cache so next validate_client_id uses DB."""
    try:
        from clients import validator as v
        v._valid_client_cache.clear()
    except Exception:
        pass
