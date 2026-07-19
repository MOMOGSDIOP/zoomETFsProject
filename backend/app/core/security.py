"""Password hashing, JWT creation, and protected-route dependencies."""

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import uuid4

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError
from passlib.context import CryptContext

from backend.app.core.settings import settings


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def _signing_key() -> str:
    if len(settings.secret_key) < 32:
        raise RuntimeError("SECRET_KEY must contain at least 32 characters")
    return settings.secret_key


def create_token(subject: str, token_type: str, expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "type": token_type,
        "iat": now,
        "exp": now + expires_delta,
        "jti": str(uuid4()),
    }
    return jwt.encode(payload, _signing_key(), algorithm="HS256")


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    subject = data.get("sub")
    if not subject:
        raise ValueError("Access tokens require a subject")
    return create_token(
        subject=str(subject),
        token_type="access",
        expires_delta=expires_delta
        or timedelta(minutes=settings.access_token_expire_minutes),
    )


def create_verification_token(email: str) -> str:
    return create_token(
        subject=email,
        token_type="password_setup",
        expires_delta=timedelta(minutes=settings.verification_token_expire_minutes),
    )


def decode_token(token: str, expected_type: str) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, _signing_key(), algorithms=["HS256"])
    except (InvalidTokenError, RuntimeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Jeton invalide ou expiré.",
        ) from exc

    if payload.get("type") != expected_type or not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Type de jeton invalide.",
        )
    return payload


def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    return str(decode_token(token, expected_type="access")["sub"])


def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
