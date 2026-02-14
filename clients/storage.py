from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.models import Client


async def get_client(session: AsyncSession, client_id: str) -> Client | None:
    result = await session.execute(select(Client).where(Client.client_id == client_id))
    return result.scalars().one_or_none()


async def create_client(
    session: AsyncSession,
    client_id: str,
    name: str | None = None,
    metadata_col: dict | None = None,
) -> Client:
    client = Client(
        client_id=client_id,
        name=name,
        status="active",
        metadata_col=metadata_col,
    )
    session.add(client)
    await session.commit()
    await session.refresh(client)
    return client


async def list_clients(session: AsyncSession) -> list[Client]:
    result = await session.execute(select(Client).order_by(Client.created_at.desc()))
    return list(result.scalars().all())
