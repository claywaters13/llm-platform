import uuid
import pytest
from database import init_db, get_session_factory
from clients.storage import get_client, create_client, list_clients
from clients.validator import validate_client_id
from tests.conftest import clear_client_cache


def _unique():
    return uuid.uuid4().hex[:12]


@pytest.fixture
async def session():
    await init_db()
    factory = get_session_factory()
    async with factory() as s:
        yield s


@pytest.mark.asyncio
async def test_create_and_get_client(session):
    cid = f"test_client_{_unique()}"
    await create_client(session, cid, name="Test Client")
    client = await get_client(session, cid)
    assert client is not None
    assert client.client_id == cid
    assert client.name == "Test Client"
    assert client.status == "active"


@pytest.mark.asyncio
async def test_get_client_not_found(session):
    client = await get_client(session, "nonexistent_" + _unique())
    assert client is None


@pytest.mark.asyncio
async def test_list_clients(session):
    c1 = f"c1_{_unique()}"
    c2 = f"c2_{_unique()}"
    await create_client(session, c1, name="One")
    await create_client(session, c2, name="Two")
    clients = await list_clients(session)
    assert len(clients) >= 2
    ids = [c.client_id for c in clients]
    assert c1 in ids
    assert c2 in ids


@pytest.mark.asyncio
async def test_validate_client_id_after_create(session):
    clear_client_cache()
    cid = f"valid_client_{_unique()}"
    await create_client(session, cid, name="Valid")
    valid = await validate_client_id(cid)
    assert valid is True


@pytest.mark.asyncio
async def test_validate_client_id_invalid(session):
    clear_client_cache()
    valid = await validate_client_id("does_not_exist")
    assert valid is False


@pytest.mark.asyncio
async def test_validate_client_id_empty(session):
    assert await validate_client_id("") is False
