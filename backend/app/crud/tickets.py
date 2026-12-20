import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.tickets import TicketsORM


async def created_ticket(db: AsyncSession, new_ticket: TicketsORM) -> TicketsORM:
    db.add(new_ticket)
    await db.commit()
    await db.refresh(new_ticket)

    return new_ticket

async def get_ticket_by_id(db: AsyncSession, ticket__uuid: uuid.UUID) -> TicketsORM | None:
    query = select(TicketsORM).where(TicketsORM.ticket_uuid == ticket__uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()

async def delete_ticket(db: AsyncSession, ticket_uuid: uuid.UUID):
    query = delete(TicketsORM).where(TicketsORM.ticket_uuid == ticket_uuid)
    result = await db.execute(query)
    await db.commit()

    # нужно реализовать
    return True

async def edit_ticket(db: AsyncSession, ticket: TicketsORM, update_data: dict ) -> TicketsORM | None:
    for field, value in update_data.items():
        setattr(ticket, field, value)

    await db.commit()
    await db.refresh(ticket)

    return ticket