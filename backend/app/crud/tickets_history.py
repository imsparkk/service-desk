import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.tickets_history import TicketsHistoryORM


async def create_ticket_history(db: AsyncSession, history: TicketsHistoryORM) -> TicketsHistoryORM:
    db.add(history)
    await db.commit()
    await db.refresh(history)

    return history


async def get_ticket_history(db: AsyncSession, ticket_uuid: uuid.UUID) -> list[TicketsHistoryORM]:
    query = (
        select(TicketsHistoryORM)
        .where(TicketsHistoryORM.ticket_uuid == ticket_uuid)
        .order_by(TicketsHistoryORM.created_at.desc())
    )
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_user_ticket_history(db: AsyncSession, user_uuid: uuid.UUID) -> list[TicketsHistoryORM]:
    query = (
        select(TicketsHistoryORM)
        .where(TicketsHistoryORM.changed_by_uuid == user_uuid)
        .order_by(TicketsHistoryORM.created_at.desc())
    )
    result = await db.execute(query)

    return list(result.scalars().all())