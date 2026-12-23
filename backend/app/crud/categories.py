import uuid

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.categories import CategoriesORM


async def create_category(db: AsyncSession, category: CategoriesORM) -> CategoriesORM:
    db.add(category)
    await db.commit()
    await db.refresh(category)

    return category


async def get_category_by_id(db: AsyncSession, category_uuid: uuid.UUID) -> CategoriesORM | None:
    query = select(CategoriesORM).where(CategoriesORM.category_uuid == category_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_category_by_name(db: AsyncSession, name: str) -> CategoriesORM | None:
    query = select(CategoriesORM).where(CategoriesORM.name == name)
    result = await db.execute(query)

    return result.scalar_one_or_none()


async def get_categories(db: AsyncSession) -> list[CategoriesORM]:
    query = select(CategoriesORM).order_by(CategoriesORM.name)
    result = await db.execute(query)

    return list(result.scalars().all())


async def update_category(db: AsyncSession, category: CategoriesORM, name: str) -> CategoriesORM:
    category.name = name

    await db.commit()
    await db.refresh(category)

    return category


async def delete_category(db: AsyncSession, category_uuid: uuid.UUID) -> bool:
    query = (
        delete(CategoriesORM)
        .where(CategoriesORM.category_uuid == category_uuid)
        .returning(CategoriesORM.category_uuid)
    )
    result = await db.execute(query)
    deleted_uuid = result.scalar_one_or_none()

    await db.commit()

    return deleted_uuid is not None