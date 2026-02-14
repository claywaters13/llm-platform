from fastapi import APIRouter
from router.strategies import STRATEGIES

router = APIRouter()


@router.get("")
async def list_strategies():
    return {"strategies": list(STRATEGIES.keys())}
