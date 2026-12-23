import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.audit_logs import AuditLogs


async def create_audit_log(db: AsyncSession, log: AuditLogs) -> AuditLogs:
    db.add(log)
    await db.commit()
    await db.refresh(log)

    return log


async def get_audit_logs(db: AsyncSession) -> list[AuditLogs]:
    query = select(AuditLogs).order_by(AuditLogs.created_at.desc())
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_audit_logs_by_user(db: AsyncSession, user_uuid: uuid.UUID) -> list[AuditLogs]:
    query = (
        select(AuditLogs)
        .where(AuditLogs.user_uuid == user_uuid)
        .order_by(AuditLogs.created_at.desc())
    )
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_audit_logs_by_action(db: AsyncSession, action: str) -> list[AuditLogs]:
    query = (
        select(AuditLogs)
        .where(AuditLogs.action == action)
        .order_by(AuditLogs.created_at.desc())
    )
    result = await db.execute(query)

    return list(result.scalars().all())