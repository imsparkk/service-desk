from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import IntegrityError

from backend.app.core.logger import logger
from backend.app.core.security import hash_password
from backend.app.crud.users import create_user, get_user_by_email
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import UserRole
from backend.app.models.users import UsersORM
from backend.app.schemas.users import CreateUser, UserResponse
from backend.dependencies.auth import AdminUserDep, CurrentUserDep

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user: CreateUser, db: db_session_dep):
    existing_user = await get_user_by_email(db=db, email=user.email)

    if existing_user:
        logger.warning("User already exists: {}", user.email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists"
        )

    new_user = UsersORM(
        email=user.email,
        password_hash=hash_password(user.password),
        role=UserRole.USER,
    )

    try:

        created_user = await create_user(db=db, user=new_user)

    except IntegrityError:
        await db.rollback()
        logger.warning("User registration conflict: {}", user.email)
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already exists",
        )

    logger.info("User created: {}", created_user.email)

    return created_user


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: CurrentUserDep):
    return current_user

@router.get("/admin", response_model=UserResponse)
async def get_admin(current_user: AdminUserDep):
    return current_user
