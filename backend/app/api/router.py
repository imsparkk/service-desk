from fastapi import APIRouter

from backend.app.api.endpoints.attachments import router as attachments_router
from backend.app.api.endpoints.audit_logs import router as audit_logs_router
from backend.app.api.endpoints.auth import router as auth_router
from backend.app.api.endpoints.categories import router as categories_router
from backend.app.api.endpoints.ticket_history import router as ticket_history_router
from backend.app.api.endpoints.ticket_responses import router as ticket_responses_router
from backend.app.api.endpoints.tickets import router as tickets_router
from backend.app.api.endpoints.users import router as users_router

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(tickets_router)
api_router.include_router(categories_router)
api_router.include_router(attachments_router)
api_router.include_router(ticket_history_router)
api_router.include_router(ticket_responses_router)
api_router.include_router(audit_logs_router)
