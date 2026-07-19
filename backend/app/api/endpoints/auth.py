"""Secure email verification and password authentication endpoints."""

import hashlib
import logging
import secrets
import string

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.security import (
    create_access_token,
    create_verification_token,
    decode_token,
    get_current_user,
    get_password_hash,
    verify_password,
)
from backend.app.schemas.auth import (
    EmailRequest,
    LoginRequest,
    SetPasswordRequest,
    TokenResponse,
    VerifyCodeRequest,
    VerifyCodeResponse,
)
from backend.app.services.email_sender import send_email_with_code
from backend.app.services.user_service import (
    create_user,
    get_db,
    get_user_by_email,
    update_user_password,
)
from backend.app.utils.cache import CacheUnavailableError, cache


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["auth"])
CODE_TTL_SECONDS = 300
LOGIN_WINDOW_SECONDS = 900
MAX_LOGIN_ATTEMPTS = 3


def generate_code(length: int = 6) -> str:
    return "".join(secrets.choice(string.digits) for _ in range(length))


def _email_key(email: str) -> str:
    return email.strip().lower()


def _code_digest(email: str, code: str) -> str:
    return hashlib.sha256(f"{_email_key(email)}:{code}".encode()).hexdigest()


def _cache_failure() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        detail="Le service d'authentification est temporairement indisponible.",
    )


@router.post("/request-code", status_code=status.HTTP_202_ACCEPTED)
async def request_code(
    payload: EmailRequest, db: Session = Depends(get_db)
) -> dict[str, str]:
    email = _email_key(str(payload.email))
    existing_user = get_user_by_email(db, email)
    if existing_user and existing_user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Un compte existe déjà avec cet email.",
        )

    code = generate_code()
    cache_key = f"auth_code:{email}"
    try:
        cache.set(cache_key, _code_digest(email, code), expire=CODE_TTL_SECONDS)
        await send_email_with_code(email, code)
    except CacheUnavailableError as exc:
        raise _cache_failure() from exc
    except Exception as exc:
        try:
            cache.delete(cache_key)
        except CacheUnavailableError:
            pass
        logger.exception("Unable to send verification email")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Le code de vérification n'a pas pu être envoyé.",
        ) from exc

    return {"message": "Code envoyé à votre adresse email."}


@router.post("/verify-code", response_model=VerifyCodeResponse)
async def verify_code(
    payload: VerifyCodeRequest, db: Session = Depends(get_db)
) -> VerifyCodeResponse:
    email = _email_key(str(payload.email))
    cache_key = f"auth_code:{email}"
    try:
        expected_digest = cache.get(cache_key)
    except CacheUnavailableError as exc:
        raise _cache_failure() from exc

    if not expected_digest or not secrets.compare_digest(
        str(expected_digest), _code_digest(email, payload.code)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Code invalide ou expiré.",
        )

    try:
        cache.delete(cache_key)
    except CacheUnavailableError as exc:
        raise _cache_failure() from exc

    return VerifyCodeResponse(
        verificationToken=create_verification_token(email),
        newUser=get_user_by_email(db, email) is None,
    )


@router.post("/set-password", response_model=TokenResponse)
async def set_password(
    payload: SetPasswordRequest, db: Session = Depends(get_db)
) -> TokenResponse:
    email = _email_key(str(payload.email))
    verification = decode_token(
        payload.verification_token, expected_type="password_setup"
    )
    if _email_key(str(verification["sub"])) != email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Le jeton ne correspond pas à cet email.",
        )

    user = get_user_by_email(db, email)
    if user and user.hashed_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mot de passe déjà défini pour cet utilisateur.",
        )

    hashed_password = get_password_hash(payload.password)
    if user:
        update_user_password(db, email, hashed_password)
    else:
        create_user(db, email=email, hashed_password=hashed_password)

    return TokenResponse(token=create_access_token({"sub": email}))


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    email = _email_key(str(payload.email))
    attempt_key = f"login_attempts:{email}"
    try:
        failed_attempts = int(cache.get(attempt_key) or 0)
    except CacheUnavailableError as exc:
        raise _cache_failure() from exc

    if failed_attempts >= MAX_LOGIN_ATTEMPTS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Trop de tentatives échouées. Réessayez dans 15 minutes.",
        )

    user = get_user_by_email(db, email)
    valid = bool(
        user
        and user.hashed_password
        and verify_password(payload.password, user.hashed_password)
    )
    if not valid:
        try:
            cache.set(attempt_key, failed_attempts + 1, expire=LOGIN_WINDOW_SECONDS)
        except CacheUnavailableError as exc:
            raise _cache_failure() from exc
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Identifiants incorrects.",
        )

    try:
        cache.delete(attempt_key)
    except CacheUnavailableError as exc:
        raise _cache_failure() from exc
    return TokenResponse(token=create_access_token({"sub": email}))


@router.get("/me")
async def current_user(email: str = Depends(get_current_user)) -> dict[str, str]:
    return {"email": email}
