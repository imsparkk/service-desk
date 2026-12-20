from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.app.core.logger import logger
from backend.app.crud.categories import get_category_by_id
from backend.app.crud.tickets import created_ticket
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import TicketPriority, TicketStatus
from backend.app.models.tickets import TicketsORM
from backend.app.schemas.tickets import TicketCreate, TicketResponse
from backend.dependencies.auth import CurrentUserDep

router = APIRouter(
    prefix="/tickets",
    tags=["Tickets"]
)

@router.post("/", response_model=TicketResponse, status_code=status.HTTP_201_CREATED)
async def create_ticket(db: db_session_dep, current_user: CurrentUserDep, ticket: TicketCreate):

    category = await get_category_by_id(
            db=db,
            category_uuid=ticket.category_uuid,
        )

    if category is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    new_ticket = TicketsORM(
            topic=ticket.topic,
            description=ticket.description,
            category_uuid=ticket.category_uuid,
            author_uuid=current_user.user_uuid,
            status=TicketStatus.NEW,
            priority=TicketPriority.LOW,
        )

    try:
        await created_ticket(
            db=db,
            new_ticket=new_ticket
        )

    except IntegrityError:
        await db.rollback()
        logger.exception("Integrity error while creating ticket")
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Could not create ticket due to a database conflict",
        )
    except SQLAlchemyError:
        await db.rollback()
        logger.exception("Database error while creating ticket")
        raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail="Database error",
        )

    logger.info(
        "Ticket created: {} by user {}",
        new_ticket.ticket_uuid,
        current_user.user_uuid,
    )

    return new_ticket
