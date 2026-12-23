import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.enums import TicketPriority, TicketStatus
from backend.app.models.tickets import TicketsORM


async def create_ticket(db: AsyncSession, ticket: TicketsORM) -> TicketsORM:
    db.add(ticket)
    await db.commit()
    await db.refresh(ticket)

    return ticket


async def get_ticket_by_id(db: AsyncSession, ticket_uuid: uuid.UUID) -> TicketsORM | None:
    query = select(TicketsORM).where(TicketsORM.ticket_uuid == ticket_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_tickets(db: AsyncSession) -> list[TicketsORM]:
    query = select(TicketsORM).order_by(TicketsORM.created_at.desc())
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_tickets_by_author(db: AsyncSession, author_uuid: uuid.UUID) -> list[TicketsORM]:
    query = select(TicketsORM).where(TicketsORM.author_uuid == author_uuid)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_tickets_by_performer(db: AsyncSession, performer_uuid: uuid.UUID) -> list[TicketsORM]:
    query = select(TicketsORM).where(TicketsORM.performer_uuid == performer_uuid)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_tickets_by_category(db: AsyncSession, category_uuid: uuid.UUID) -> list[TicketsORM]:
    query = select(TicketsORM).where(TicketsORM.category_uuid == category_uuid)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_tickets_by_status(db: AsyncSession, status: TicketStatus) -> list[TicketsORM]:
    query = select(TicketsORM).where(TicketsORM.status == status)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_tickets_by_priority(db: AsyncSession, priority: TicketPriority) -> list[TicketsORM]:
    query = select(TicketsORM).where(TicketsORM.priority == priority)
    result = await db.execute(query)

    return list(result.scalars().all())


async def edit_ticket(db: AsyncSession, ticket: TicketsORM, update_data: dict) -> TicketsORM:
    for field, value in update_data.items():
        setattr(ticket, field, value)

    await db.commit()
    await db.refresh(ticket)

    return ticket


async def assign_ticket(db: AsyncSession, ticket: TicketsORM, performer_uuid: uuid.UUID) -> TicketsORM:
    ticket.performer_uuid = performer_uuid

    await db.commit()
    await db.refresh(ticket)

    return ticket


async def update_ticket_status(db: AsyncSession, ticket: TicketsORM, status: TicketStatus) -> TicketsORM:
    ticket.status = status

    await db.commit()
    await db.refresh(ticket)

    return ticket


async def update_ticket_priority(db: AsyncSession, ticket: TicketsORM, priority: TicketPriority) -> TicketsORM:
    ticket.priority = priority

    await db.commit()
    await db.refresh(ticket)

    return ticket


async def delete_ticket(db: AsyncSession, ticket_uuid: uuid.UUID) -> bool:
    query = (
        delete(TicketsORM)
        .where(TicketsORM.ticket_uuid == ticket_uuid)
        .returning(TicketsORM.ticket_uuid)
    )
    result = await db.execute(query)
    deleted_uuid = result.scalar_one_or_none()

    await db.commit()

    return deleted_uuid is not None