import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.crud.ticket_responses import (
    create_ticket_response,
    get_ticket_response,
)
from backend.app.crud.tickets import get_ticket_by_id
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import UserRole
from backend.app.models.ticket_responses import TicketResponsesORM
from backend.app.schemas.ticket_responses import (
    TicketResponseCreate,
    TicketResponseSchema,
)
from backend.dependencies.auth import CurrentUserDep

router = APIRouter(prefix="/tickets", tags=["Ticket Responses"])

@router.post("/{ticket_uuid}/response", response_model=TicketResponseSchema, status_code=status.HTTP_201_CREATED)
async def create_response(ticket_uuid: uuid.UUID, data: TicketResponseCreate, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    if current_user.role != UserRole.PERFORMER or ticket.performer_uuid != current_user.user_uuid:
        raise HTTPException(status_code=403, detail="Only the assigned performer can respond")
    if await get_ticket_response(db=db, ticket_uuid=ticket_uuid) is not None:
        raise HTTPException(status_code=409, detail="Official response already exists")
    response = TicketResponsesORM(ticket_uuid=ticket_uuid, performer_uuid=current_user.user_uuid, response_text=data.response_text.strip())
    try:
        return await create_ticket_response(db=db, response=response)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Official response already exists")

@router.get("/{ticket_uuid}/response", response_model=TicketResponseSchema)
async def get_response(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    allowed = current_user.role == UserRole.ADMIN or ticket.author_uuid == current_user.user_uuid or (current_user.role == UserRole.PERFORMER and ticket.performer_uuid == current_user.user_uuid)
    if not allowed:
        raise HTTPException(status_code=403, detail="Access denied")
    response = await get_ticket_response(db=db, ticket_uuid=ticket_uuid)
    if response is None:
        raise HTTPException(status_code=404, detail="Official response not found")
    return response
