import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.ticket_responses import TicketResponsesORM


async def create_ticket_response(db: AsyncSession, response: TicketResponsesORM) -> TicketResponsesORM:
    db.add(response)
    await db.commit()
    await db.refresh(response)

    return response


async def get_ticket_response(db: AsyncSession, ticket_uuid: uuid.UUID) -> TicketResponsesORM | None:
    query = select(TicketResponsesORM).where(TicketResponsesORM.ticket_uuid == ticket_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()