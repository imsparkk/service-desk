import uuid

from fastapi import APIRouter, HTTPException

from backend.app.crud.tickets import get_ticket_by_id
from backend.app.crud.tickets_history import get_ticket_history
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import UserRole
from backend.app.schemas.tickets_history import TicketHistoryResponse
from backend.dependencies.auth import CurrentUserDep

router = APIRouter(prefix="/tickets", tags=["Ticket History"])

@router.get("/{ticket_uuid}/history", response_model=list[TicketHistoryResponse])
async def get_history(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    allowed = current_user.role == UserRole.ADMIN or ticket.author_uuid == current_user.user_uuid or (current_user.role == UserRole.PERFORMER and ticket.performer_uuid == current_user.user_uuid)
    if not allowed:
        raise HTTPException(status_code=403, detail="Access denied")
    return await get_ticket_history(db=db, ticket_uuid=ticket_uuid)
