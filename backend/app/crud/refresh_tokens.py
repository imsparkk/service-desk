import uuid
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from backend.app.models.refresh_tokens import RefreshTokensORM

async def create_refresh_token(db: AsyncSession, token: RefreshTokensORM) -> RefreshTokensORM:
    db.add(token)
    await db.commit()
    await db.refresh(token)
    return token

async def get_refresh_token(db: AsyncSession, token_hash: str) -> RefreshTokensORM | None:
    result = await db.execute(select(RefreshTokensORM).where(RefreshTokensORM.token_hash == token_hash))
    return result.scalar_one_or_none()

async def delete_refresh_token(db: AsyncSession, token_hash: str) -> bool:
    result = await db.execute(delete(RefreshTokensORM).where(RefreshTokensORM.token_hash == token_hash).returning(RefreshTokensORM.token_uuid))
    deleted = result.scalar_one_or_none()
    await db.commit()
    return deleted is not None

async def delete_user_refresh_tokens(db: AsyncSession, user_uuid: uuid.UUID) -> None:
    await db.execute(delete(RefreshTokensORM).where(RefreshTokensORM.user_uuid == user_uuid))
    await db.commit()
