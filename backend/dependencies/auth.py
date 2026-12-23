from collections.abc import Callable
from typing import Annotated
from uuid import UUID

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from backend.app.core.security import decode_access_token
from backend.app.crud.users import get_user_by_id
from backend.app.database.dependencies import db_session_dep
from backend.app.models.enums import UserRole
from backend.app.models.users import UsersORM

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: db_session_dep) -> UsersORM:
    try:
        payload = decode_access_token(token)
        user_uuid = UUID(payload["sub"])

    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = await get_user_by_id(db=db, user_uuid=user_uuid)

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user

CurrentUserDep = Annotated[
    UsersORM,
    Depends(get_current_user),
]


def require_role(*roles: UserRole) -> Callable:
    async def role_checker(current_user: CurrentUserDep) -> UsersORM:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker


PerformerUserDep = Annotated[
    UsersORM,
    Depends(require_role(UserRole.PERFORMER)),
]

AdminUserDep = Annotated[
    UsersORM,
    Depends(require_role(UserRole.ADMIN)),
]
