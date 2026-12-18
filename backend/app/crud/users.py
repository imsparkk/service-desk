import uuid
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.enums import UserRole
from backend.app.models.users import UsersORM


async def create_user(db: AsyncSession, user: UsersORM,) -> UsersORM:
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user

async def get_user_by_id(db: AsyncSession, user_uuid: uuid.UUID) -> UsersORM | None:
    query = select(UsersORM).where(UsersORM.user_uuid == user_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()

async def get_users_by_role(db: AsyncSession, role: UserRole) -> Sequence[UsersORM]:
    query = select(UsersORM).where(UsersORM.role == role)
    result = await db.execute(query)

    return result.scalars().all()

async def get_user_by_email(db: AsyncSession, email: str) -> UsersORM | None:
    query = select(UsersORM).where(UsersORM.email == email)
    result = await db.execute(query)

    return result.scalar_one_or_none()