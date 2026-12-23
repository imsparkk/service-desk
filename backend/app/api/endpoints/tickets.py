import uuid
from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.crud.categories import get_category_by_id
from backend.app.crud.tickets import (
    assign_ticket,
    create_ticket,
    delete_ticket,
    edit_ticket,
    get_ticket_by_id,
    get_tickets,
    get_tickets_by_author,
    get_tickets_by_performer,
    update_ticket_priority,
    update_ticket_status,
)
from backend.app.crud.users import get_user_by_id
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import TicketPriority, TicketStatus, UserRole
from backend.app.models.tickets import TicketsORM
from backend.app.models.tickets_history import TicketsHistoryORM
from backend.app.schemas.tickets import (
    TicketAssign,
    TicketCreate,
    TicketPriorityUpdate,
    TicketResponse,
    TicketStatusUpdate,
    TicketUpdate,
)
from backend.dependencies.auth import AdminUserDep, CurrentUserDep

router = APIRouter(prefix="/tickets", tags=["Tickets"])

async def _ticket_or_404(db, ticket_uuid):
    ticket = await get_ticket_by_id(db=db, ticket_uuid=ticket_uuid)
    if ticket is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return ticket

def _check_ticket_access(ticket, user):
    if user.role == UserRole.ADMIN or ticket.author_uuid == user.user_uuid or (user.role == UserRole.PERFORMER and ticket.performer_uuid == user.user_uuid):
        return
    raise HTTPException(status_code=403, detail="Access denied")

async def _history(db, ticket, user, field, old, new):
    if str(old) == str(new):
        return
    db.add(TicketsHistoryORM(ticket_uuid=ticket.ticket_uuid, changed_by_uuid=user.user_uuid, field_name=field, old_value=str(old) if old is not None else None, new_value=str(new) if new is not None else None))

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_new_ticket(data: TicketCreate, db: db_session_dep, current_user: CurrentUserDep):
    category = await get_category_by_id(db=db, category_uuid=data.category_uuid)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    ticket = TicketsORM(topic=data.topic, description=data.description, category_uuid=data.category_uuid, author_uuid=current_user.user_uuid, status=TicketStatus.NEW, priority=TicketPriority.LOW)
    return await create_ticket(db=db, ticket=ticket)

@router.get("/", response_model=list[TicketResponse])
async def get_all_tickets(db: db_session_dep, current_user: CurrentUserDep):
    if current_user.role == UserRole.ADMIN:
        return await get_tickets(db=db)
    if current_user.role == UserRole.PERFORMER:
        return await get_tickets_by_performer(db=db, performer_uuid=current_user.user_uuid)
    return await get_tickets_by_author(db=db, author_uuid=current_user.user_uuid)

@router.get("/{ticket_uuid}", response_model=TicketResponse)
async def get_ticket(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    _check_ticket_access(ticket, current_user)
    return ticket

@router.patch("/{ticket_uuid}", response_model=TicketResponse)
async def edit_ticket_data(ticket_uuid: uuid.UUID, data: TicketUpdate, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    if current_user.role != UserRole.ADMIN:
        if ticket.author_uuid != current_user.user_uuid:
            raise HTTPException(status_code=403, detail="Access denied")
        if ticket.status != TicketStatus.NEW:
            raise HTTPException(status_code=400, detail="Only new tickets can be edited")
    changes = data.model_dump(exclude_unset=True, exclude_none=True)
    for field, value in changes.items():
        old = getattr(ticket, field)
        setattr(ticket, field, value)
        await _history(db, ticket, current_user, field, old, value)
    await db.commit()
    await db.refresh(ticket)
    return ticket

@router.patch("/{ticket_uuid}/assign", response_model=TicketResponse)
async def assign_ticket_to_performer(ticket_uuid: uuid.UUID, data: TicketAssign, db: db_session_dep, current_user: AdminUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    performer = await get_user_by_id(db=db, user_uuid=data.performer_uuid)
    if performer is None or performer.role != UserRole.PERFORMER:
        raise HTTPException(status_code=404, detail="Performer not found")
    old = ticket.performer_uuid
    ticket.performer_uuid = performer.user_uuid
    await _history(db, ticket, current_user, "performer_uuid", old, performer.user_uuid)
    await db.commit()
    await db.refresh(ticket)
    return ticket

@router.patch("/{ticket_uuid}/status", response_model=TicketResponse)
async def change_ticket_status(ticket_uuid: uuid.UUID, data: TicketStatusUpdate, db: db_session_dep, current_user: CurrentUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    if current_user.role != UserRole.ADMIN and not (current_user.role == UserRole.PERFORMER and ticket.performer_uuid == current_user.user_uuid):
        raise HTTPException(status_code=403, detail="Only assigned performer or administrator can change status")
    old = ticket.status
    ticket.status = data.status
    ticket.closed_at = datetime.now(UTC) if data.status in {TicketStatus.CLOSED, TicketStatus.REJECTED} else None
    await _history(db, ticket, current_user, "status", old, data.status)
    await db.commit()
    await db.refresh(ticket)
    return ticket

@router.patch("/{ticket_uuid}/priority", response_model=TicketResponse)
async def change_ticket_priority(ticket_uuid: uuid.UUID, data: TicketPriorityUpdate, db: db_session_dep, current_user: AdminUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    old = ticket.priority
    ticket.priority = data.priority
    await _history(db, ticket, current_user, "priority", old, data.priority)
    await db.commit()
    await db.refresh(ticket)
    return ticket

@router.delete("/{ticket_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_ticket(ticket_uuid: uuid.UUID, db: db_session_dep, current_user: AdminUserDep):
    ticket = await _ticket_or_404(db, ticket_uuid)
    try:
        await delete_ticket(db=db, ticket_uuid=ticket_uuid)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Ticket has related records and cannot be deleted")
