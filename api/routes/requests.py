from fastapi import APIRouter, Query, HTTPException
from database import get_session_factory
from storage.storage import get_request_by_id, list_requests

router = APIRouter()


@router.get("")
async def requests_list(
    client_id: str | None = Query(None),
    conversation_id: str | None = Query(None),
    limit: int = Query(50, le=100),
    offset: int = Query(0, ge=0),
):
    session_factory = get_session_factory()
    async with session_factory() as session:
        items = await list_requests(session, client_id=client_id, conversation_id=conversation_id, limit=limit, offset=offset)
        return {"data": items}


@router.get("/{request_id}")
async def request_detail(request_id: str):
    session_factory = get_session_factory()
    async with session_factory() as session:
        item = await get_request_by_id(session, request_id)
        if not item:
            raise HTTPException(status_code=404, detail="Request not found")
        return item
