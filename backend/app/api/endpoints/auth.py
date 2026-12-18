from fastapi import APIRouter, HTTPException, status

from backend.app.core.security import create_access_token
from backend.app.database.dependencies import db_session_dep
from backend.app.schemas.auth import LoginRequest, TokenResponse
from backend.app.services.auth import authenticate_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post("/login", response_model=TokenResponse)
async def login_user(user: LoginRequest, db: db_session_dep):
    
    authenticated_user = await authenticate_user(
        db=db,
        email=user.email,
        password=user.password,
    )

    if not authenticated_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(
        user_uuid=str(authenticated_user.user_uuid),
    )

    return TokenResponse(access_token=access_token)