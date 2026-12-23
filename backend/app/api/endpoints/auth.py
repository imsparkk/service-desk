from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
from fastapi import APIRouter, HTTPException, status
from sqlalchemy.exc import SQLAlchemyError

from backend.app.core.logger import logger
from backend.app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    hash_token,
)
from backend.app.crud.refresh_tokens import create_refresh_token as save_refresh_token
from backend.app.crud.refresh_tokens import delete_refresh_token, get_refresh_token
from backend.app.database.dependencies import db_session_dep
from backend.app.models.refresh_tokens import RefreshTokensORM
from backend.app.schemas.auth import (
    LoginRequest,
    LogoutResponse,
    RefreshRequest,
    TokenResponse,
)
from backend.app.services.auth import authenticate_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=TokenResponse)
async def login_user(user: LoginRequest, db: db_session_dep):
    authenticated_user = await authenticate_user(db=db, email=str(user.email), password=user.password)
    if authenticated_user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password", headers={"WWW-Authenticate": "Bearer"})
    access_token = create_access_token(user_uuid=str(authenticated_user.user_uuid))
    refresh_token = create_refresh_token(user_uuid=str(authenticated_user.user_uuid))
    payload = decode_refresh_token(refresh_token)
    token_record = RefreshTokensORM(user_uuid=authenticated_user.user_uuid, token_hash=hash_token(refresh_token), expires_at=datetime.fromtimestamp(payload["exp"], UTC))
    await save_refresh_token(db=db, token=token_record)
    return TokenResponse(access_token=access_token, refresh_token=refresh_token)

@router.post("/refresh", response_model=TokenResponse)
async def refresh_tokens(data: RefreshRequest, db: db_session_dep):
    try:
        payload = decode_refresh_token(data.refresh_token)
        user_uuid = UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired refresh token")
    token_hash = hash_token(data.refresh_token)
    stored_token = await get_refresh_token(db=db, token_hash=token_hash)
    if stored_token is None or stored_token.user_uuid != user_uuid or stored_token.expires_at <= datetime.now(UTC):
        raise HTTPException(status_code=401, detail="Refresh token revoked or expired")
    await delete_refresh_token(db=db, token_hash=token_hash)
    new_access = create_access_token(user_uuid=str(user_uuid))
    new_refresh = create_refresh_token(user_uuid=str(user_uuid))
    new_payload = decode_refresh_token(new_refresh)
    await save_refresh_token(db=db, token=RefreshTokensORM(user_uuid=user_uuid, token_hash=hash_token(new_refresh), expires_at=datetime.fromtimestamp(new_payload["exp"], UTC)))
    return TokenResponse(access_token=new_access, refresh_token=new_refresh)

@router.post("/logout", response_model=LogoutResponse)
async def logout(data: RefreshRequest, db: db_session_dep):
    try:
        decode_refresh_token(data.refresh_token)
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    await delete_refresh_token(db=db, token_hash=hash_token(data.refresh_token))
    return LogoutResponse(message="Successfully logged out")
