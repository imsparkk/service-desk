import uuid

from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.core.logger import logger
from backend.app.core.security import hash_password, verify_password
from backend.app.crud.refresh_tokens import delete_user_refresh_tokens
from backend.app.crud.users import (
    create_user,
    get_user_by_email,
    get_user_by_id,
    get_users,
    update_user_email,
    update_user_password,
    update_user_role,
)
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import UserRole
from backend.app.models.users import UsersORM
from backend.app.schemas.users import (
    CreateUser,
    UserEmailUpdate,
    UserPasswordUpdate,
    UserResponse,
    UserRoleUpdate,
)
from backend.dependencies.auth import AdminUserDep, CurrentUserDep

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(data: CreateUser, db: db_session_dep):
    existing_user = await get_user_by_email(db=db, email=str(data.email))
    if existing_user is not None:
        raise HTTPException(status_code=409, detail="User already exists")
    new_user = UsersORM(email=str(data.email), password_hash=hash_password(data.password), role=UserRole.USER)
    try:
        created_user = await create_user(db=db, user=new_user)
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="User already exists")
    logger.info("User created: {}", created_user.email)
    return created_user

@router.get("/me", response_model=UserResponse)
async def get_my_profile(current_user: CurrentUserDep):
    return current_user

@router.get("/", response_model=list[UserResponse])
async def get_all_users(db: db_session_dep, current_user: AdminUserDep):
    return await get_users(db=db)

@router.get("/{user_uuid}", response_model=UserResponse)
async def get_user(user_uuid: uuid.UUID, db: db_session_dep, current_user: CurrentUserDep):
    if current_user.role != UserRole.ADMIN and current_user.user_uuid != user_uuid:
        raise HTTPException(status_code=403, detail="Access denied")
    user = await get_user_by_id(db=db, user_uuid=user_uuid)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@router.patch("/me/email", response_model=UserResponse)
async def change_email(data: UserEmailUpdate, db: db_session_dep, current_user: CurrentUserDep):
    try:
        return await update_user_email(db=db, user=current_user, email=str(data.email))
    except IntegrityError:
        await db.rollback()
        raise HTTPException(status_code=409, detail="Email already exists")

@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(data: UserPasswordUpdate, db: db_session_dep, current_user: CurrentUserDep):
    if not verify_password(data.current_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="Incorrect current password")
    await update_user_password(db=db, user=current_user, password_hash=hash_password(data.new_password))
    await delete_user_refresh_tokens(db=db, user_uuid=current_user.user_uuid)

@router.patch("/{user_uuid}/role", response_model=UserResponse)
async def change_user_role(user_uuid: uuid.UUID, data: UserRoleUpdate, db: db_session_dep, current_user: AdminUserDep):
    user = await get_user_by_id(db=db, user_uuid=user_uuid)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    if user.user_uuid == current_user.user_uuid and data.role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="You cannot remove your own administrator role")
    return await update_user_role(db=db, user=user, role=data.role)
