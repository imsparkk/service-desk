import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.attachments import AttachmentsORM


async def create_attachment(db: AsyncSession, attachment: AttachmentsORM) -> AttachmentsORM:
    db.add(attachment)
    await db.commit()
    await db.refresh(attachment)

    return attachment


async def get_attachment_by_id(db: AsyncSession, attachment_uuid: uuid.UUID) -> AttachmentsORM | None:
    query = select(AttachmentsORM).where(AttachmentsORM.attachment_uuid == attachment_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_attachments_by_ticket(db: AsyncSession, ticket_uuid: uuid.UUID) -> list[AttachmentsORM]:
    query = select(AttachmentsORM).where(AttachmentsORM.ticket_uuid == ticket_uuid)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_attachments_by_author(db: AsyncSession, author_uuid: uuid.UUID) -> list[AttachmentsORM]:
    query = select(AttachmentsORM).where(AttachmentsORM.author_uuid == author_uuid)
    result = await db.execute(query)

    return list(result.scalars().all())


async def delete_attachment(db: AsyncSession, attachment_uuid: uuid.UUID) -> bool:
    query = (
        delete(AttachmentsORM)
        .where(AttachmentsORM.attachment_uuid == attachment_uuid)
        .returning(AttachmentsORM.attachment_uuid)
    )
    result = await db.execute(query)
    deleted_uuid = result.scalar_one_or_none()

    await db.commit()

    return deleted_uuid is not None