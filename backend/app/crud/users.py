import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.enums import UserRole
from backend.app.models.users import UsersORM


async def create_user(db: AsyncSession, user: UsersORM) -> UsersORM:
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return user


async def get_user_by_id(db: AsyncSession, user_uuid: uuid.UUID) -> UsersORM | None:
    query = select(UsersORM).where(UsersORM.user_uuid == user_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_user_by_email(db: AsyncSession, email: str) -> UsersORM | None:
    query = select(UsersORM).where(UsersORM.email == email)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_users(db: AsyncSession) -> list[UsersORM]:
    query = select(UsersORM)
    result = await db.execute(query)

    return list(result.scalars().all())


async def get_users_by_role(db: AsyncSession, role: UserRole) -> list[UsersORM]:
    query = select(UsersORM).where(UsersORM.role == role)
    result = await db.execute(query)

    return list(result.scalars().all())


async def update_user_email(db: AsyncSession, user: UsersORM, email: str) -> UsersORM:
    user.email = email

    await db.commit()
    await db.refresh(user)

    return user


async def update_user_password(db: AsyncSession, user: UsersORM, password_hash: str) -> UsersORM:
    user.password_hash = password_hash

    await db.commit()
    await db.refresh(user)

    return user


async def update_user_role(db: AsyncSession, user: UsersORM, role: UserRole) -> UsersORM:
    user.role = role

    await db.commit()
    await db.refresh(user)

    return user


async def delete_user(db: AsyncSession, user_uuid: uuid.UUID) -> bool:
    query = (
        delete(UsersORM)
        .where(UsersORM.user_uuid == user_uuid)
        .returning(UsersORM.user_uuid)
    )
    result = await db.execute(query)
    deleted_uuid = result.scalar_one_or_none()

    await db.commit()

    return deleted_uuid is not None