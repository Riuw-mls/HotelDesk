"""Registration, e-mail verification, login/logout and current user."""

from __future__ import annotations

import secrets
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.audit import audit
from app.config import settings
from app.models import Role, User
from app.schemas import (
    LoginIn,
    ProfileUpdate,
    RegisterIn,
    RegisterOut,
    TokenOut,
    UserOut,
    VerifyEmailIn,
)
from app.security import (
    CurrentUser,
    DbSession,
    clear_login_failures,
    create_access_token,
    hash_password,
    is_login_locked,
    oauth2_scheme,
    register_login_failure,
    revoke_token,
    verify_password,
)
from app.services.validation import normalize_email

router = APIRouter(prefix="/api", tags=["auth"])

# A pre-computed hash used to keep timing similar for unknown e-mails.
_DUMMY_HASH = hash_password("timing-equalizer", iterations=1000)


def user_out(user: User) -> UserOut:
    return UserOut(
        id=user.id,
        email=user.email,
        full_name=user.full_name,
        phone=user.phone,
        role=user.role.name,
        email_verified=user.email_verified,
        is_active=user.is_active,
        preferred_language=user.preferred_language,
        created_at=user.created_at,
    )


@router.post("/auth/register", response_model=RegisterOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: DbSession, request: Request) -> RegisterOut:
    if db.scalar(select(User).where(User.email == payload.email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "Email is already registered")
    role = db.scalar(select(Role).where(Role.name == "user"))
    if role is None:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Roles are not seeded")
    token = secrets.token_urlsafe(24)
    user = User(
        email=payload.email,
        full_name=payload.full_name,
        phone=payload.phone,
        password_hash=hash_password(payload.password),
        role_id=role.id,
        verification_token=token,
        preferred_language=payload.preferred_language,
    )
    db.add(user)
    db.flush()
    audit(db, "user.register", user_id=user.id, entity="user", entity_id=user.id, request=request)
    db.commit()
    db.refresh(user)
    return RegisterOut(
        user=user_out(user),
        message="Registered. Please verify your e-mail before booking.",
        verification_token=token if settings.demo_return_verification_token else None,
    )


@router.post("/auth/verify-email", response_model=UserOut)
def verify_email(payload: VerifyEmailIn, db: DbSession, request: Request) -> UserOut:
    user = db.scalar(select(User).where(User.verification_token == payload.token))
    if user is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid or used verification token")
    user.email_verified = True
    user.verification_token = None
    audit(db, "user.verify_email", user_id=user.id, entity="user", entity_id=user.id, request=request)
    db.commit()
    return user_out(user)


def _authenticate(db: DbSession, email: str, password: str, request: Request) -> TokenOut:
    email = normalize_email(email)
    if is_login_locked(email):
        audit(db, "auth.login_locked", details={"email": email}, request=request)
        db.commit()
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Too many failed attempts, try later")
    user = db.scalar(select(User).where(User.email == email))
    valid = verify_password(password, user.password_hash if user else _DUMMY_HASH)
    if user is None or not valid or not user.is_active:
        register_login_failure(email)
        audit(
            db,
            "auth.login_failed",
            user_id=user.id if user else None,
            details={"email": email},
            request=request,
        )
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    clear_login_failures(email)
    audit(db, "auth.login", user_id=user.id, entity="user", entity_id=user.id, request=request)
    db.commit()
    return TokenOut(
        access_token=create_access_token(user),
        expires_in=settings.jwt_expire_minutes * 60,
        user=user_out(user),
    )


@router.post("/auth/login", response_model=TokenOut)
def login(payload: LoginIn, db: DbSession, request: Request) -> TokenOut:
    return _authenticate(db, payload.email, payload.password, request)


@router.post("/auth/token", response_model=TokenOut, include_in_schema=True)
def token_form(
    form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession, request: Request
) -> TokenOut:
    """OAuth2 password flow used by the Swagger 'Authorize' button."""
    return _authenticate(db, form.username, form.password, request)


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    user: CurrentUser,
    db: DbSession,
    request: Request,
    token: Annotated[str | None, Depends(oauth2_scheme)],
) -> None:
    if token:
        revoke_token(token)
    audit(db, "auth.logout", user_id=user.id, request=request)
    db.commit()


@router.get("/auth/me", response_model=UserOut)
def me(user: CurrentUser) -> UserOut:
    return user_out(user)


@router.patch("/users/me", response_model=UserOut, tags=["profile"])
def update_profile(payload: ProfileUpdate, user: CurrentUser, db: DbSession) -> UserOut:
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user_out(user)
