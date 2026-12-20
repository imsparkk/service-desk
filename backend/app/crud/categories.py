import uuid
from collections.abc import Sequence

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.models.categories import CategoriesORM


async def add_category(db: AsyncSession, category: CategoriesORM) -> CategoriesORM:
    db.add(category)
    await db.commit()
    await db.refresh(category)

    return category

async def delete_category(db: AsyncSession, category: CategoriesORM):
    delete(CategoriesORM).where(CategoriesORM.category_uuid == category.category_uuid)

    # нужно реализовать
    return True

async def get_all_categories(db: AsyncSession) -> Sequence[CategoriesORM]:
    query = select(CategoriesORM)
    result = await db.execute(query)

    return result.scalars().all()

async def get_category_by_id(db: AsyncSession, category_uuid: uuid.UUID) -> CategoriesORM | None:
    query = select(CategoriesORM).where(CategoriesORM.category_uuid == category_uuid)
    result = await db.execute(query)

    return result.scalar_one_or_none()