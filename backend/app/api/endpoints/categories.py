import uuid
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError
from backend.app.crud.categories import create_category, delete_category, get_categories, get_category_by_id, get_category_by_name, update_category
from backend.app.database.dependencies import db_session_dep
from backend.app.models.categories import CategoriesORM
from backend.app.schemas.categories import CategoryCreate, CategoryResponse, CategoryUpdate
from backend.dependencies.auth import CurrentUserDep, AdminUserDep

router = APIRouter(prefix="/categories", tags=["Categories"])

@router.post("/", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
async def create_new_category(data: CategoryCreate, db: db_session_dep, current_user: AdminUserDep):
    if await get_category_by_name(db=db, name=data.name):
        raise HTTPException(status_code=409, detail="Category already exists")
    try:
        return await create_category(db=db, category=CategoriesORM(name=data.name.strip()))
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Category already exists")

@router.get("/", response_model=list[CategoryResponse])
async def list_categories(db: db_session_dep, current_user: CurrentUserDep):
    return await get_categories(db=db)

@router.get("/{category_uuid}", response_model=CategoryResponse)
async def get_category(category_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    category = await get_category_by_id(db=db, category_uuid=category_uuid)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@router.patch("/{category_uuid}", response_model=CategoryResponse)
async def edit_category(category_uuid: uuid.UUID, data: CategoryUpdate, db: db_session_dep, current_user: AdminUserDep):
    category = await get_category_by_id(db=db, category_uuid=category_uuid)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    existing = await get_category_by_name(db=db, name=data.name.strip())
    if existing is not None and existing.category_uuid != category_uuid:
        raise HTTPException(status_code=409, detail="Category already exists")
    try:
        return await update_category(db=db, category=category, name=data.name.strip())
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Category already exists")

@router.delete("/{category_uuid}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_category(category_uuid: uuid.UUID, db: db_session_dep, current_user: AdminUserDep):
    category = await get_category_by_id(db=db, category_uuid=category_uuid)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found")
    try:
        await delete_category(db=db, category_uuid=category_uuid)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Category is used by tickets")
