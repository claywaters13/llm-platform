from fastapi import APIRouter, HTTPException
from api.schemas import ClientCreate
from database import get_session_factory
from clients.storage import get_client, create_client, list_clients

router = APIRouter()


@router.post("")
async def register_client(body: ClientCreate):
    session_factory = get_session_factory()
    async with session_factory() as session:
        existing = await get_client(session, body.client_id)
        if existing:
            raise HTTPException(status_code=400, detail="Client already exists")
        client = await create_client(
            session,
            client_id=body.client_id,
            name=body.name,
            metadata_col=body.metadata,
        )
        return {
            "client_id": client.client_id,
            "name": client.name,
            "status": client.status,
            "created_at": client.created_at.isoformat() if client.created_at else None,
        }


@router.get("")
async def clients_list():
    session_factory = get_session_factory()
    async with session_factory() as session:
        clients = await list_clients(session)
        return {
            "data": [
                {"client_id": c.client_id, "name": c.name, "status": c.status, "created_at": c.created_at.isoformat() if c.created_at else None}
                for c in clients
            ]
        }


@router.get("/{client_id}")
async def client_detail(client_id: str):
    session_factory = get_session_factory()
    async with session_factory() as session:
        client = await get_client(session, client_id)
        if not client:
            raise HTTPException(status_code=404, detail="Client not found")
        return {
            "client_id": client.client_id,
            "name": client.name,
            "status": client.status,
            "created_at": client.created_at.isoformat() if client.created_at else None,
            "updated_at": client.updated_at.isoformat() if client.updated_at else None,
        }
