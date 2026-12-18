from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.security import verify_password
from backend.app.crud.users import get_user_by_email
from backend.app.models.users import UsersORM


async def authenticate_user(db: AsyncSession, email: str, password: str) -> UsersORM | None:
    user = await get_user_by_email(db=db, email=email)

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    return user