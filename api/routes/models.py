from fastapi import APIRouter
from providers.registry import list_models

router = APIRouter()


@router.get("")
async def list_models_route():
    return {"data": list_models()}
