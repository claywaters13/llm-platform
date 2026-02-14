from fastapi import APIRouter
from api.routes import chat, models, strategies, costs, requests as requests_route, clients, dashboard

api_router = APIRouter(prefix="/v1")
api_router.include_router(chat.router, tags=["chat"])
api_router.include_router(models.router, prefix="/models", tags=["models"])
api_router.include_router(strategies.router, prefix="/strategies", tags=["strategies"])
api_router.include_router(costs.router, prefix="/costs", tags=["costs"])
api_router.include_router(requests_route.router, prefix="/requests", tags=["requests"])
api_router.include_router(clients.router, prefix="/clients", tags=["clients"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
