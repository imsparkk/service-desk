from fastapi.routing import APIRouter

from backend.app.api.endpoints.auth import router as auth_router
from backend.app.api.endpoints.tickets import router as tickets_router
from backend.app.api.endpoints.users import router as users_router

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(users_router)
api_router.include_router(auth_router)
api_router.include_router(tickets_router)