import hashlib
import secrets
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from backend.app.core.config import settings

hasher = PasswordHash.recommended()
ALGORITHM = settings.ALGORITHM
ACCESS_TOKEN_EXPIRE_MINUTES = settings.ACCESS_TOKEN_EXPIRE_MINUTES
REFRESH_TOKEN_EXPIRE_DAYS = 30

def hash_password(password: str) -> str:
    return hasher.hash(password)

def verify_password(password: str, hashed_password: str) -> bool:
    return hasher.verify(password, hashed_password)

def create_access_token(user_uuid: str) -> str:
    now = datetime.now(UTC)
    payload = {"sub": user_uuid, "iat": now, "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES), "type": "access"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(user_uuid: str) -> str:
    now = datetime.now(UTC)
    payload = {"sub": user_uuid, "jti": secrets.token_urlsafe(32), "iat": now, "exp": now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS), "type": "refresh"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITHM)

def decode_access_token(token: str) -> dict:
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp", "iat", "type"]})
    if payload["type"] != "access":
        raise jwt.InvalidTokenError("Invalid token type")
    return payload

def decode_refresh_token(token: str) -> dict:
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "jti", "exp", "iat", "type"]})
    if payload["type"] != "refresh":
        raise jwt.InvalidTokenError("Invalid token type")
    return payload

def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
