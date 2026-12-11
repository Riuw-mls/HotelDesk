"""Password hashing (PBKDF2-SHA256), JWT tokens and role-based access control."""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import threading
import time
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import User

_ALGO = "pbkdf2_sha256"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)

_revoked_jti: set[str] = set()
_failures: dict[str, list[float]] = {}
_lock = threading.Lock()


def _secret() -> str:
    if len(settings.jwt_secret) < 32:
        raise RuntimeError("JWT_SECRET must be set to at least 32 characters")
    return settings.jwt_secret


def hash_password(password: str, iterations: int | None = None) -> str:
    """Hash a password with a random 16-byte salt using PBKDF2-HMAC-SHA256."""
    rounds = iterations or settings.password_hash_iterations
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, rounds)
    return "$".join([_ALGO, str(rounds), base64.b64encode(salt).decode(), base64.b64encode(digest).decode()])


def verify_password(password: str, stored: str) -> bool:
    """Constant-time comparison of a password against a stored hash."""
    try:
        algo, rounds, salt_b64, digest_b64 = stored.split("$")
    except ValueError:
        return False
    if algo != _ALGO:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), base64.b64decode(salt_b64), int(rounds))
    return hmac.compare_digest(digest, base64.b64decode(digest_b64))


def create_access_token(user: User) -> str:
    now = datetime.now(UTC)
    payload = {
        "sub": str(user.id),
        "role": user.role.name,
        "iat": now,
        "exp": now + timedelta(minutes=settings.jwt_expire_minutes),
        "jti": secrets.token_hex(12),
        "iss": "qonaqhub",
    }
    return jwt.encode(payload, _secret(), algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> dict[str, object]:
    """Decode and validate a JWT; only HS256 is accepted (blocks alg=none attacks)."""
    data: dict[str, object] = jwt.decode(
        token,
        _secret(),
        algorithms=[settings.jwt_algorithm],
        issuer="qonaqhub",
        options={"require": ["exp", "sub", "jti"]},
    )
    if data["jti"] in _revoked_jti:
        raise jwt.InvalidTokenError("Token revoked")
    return data


def revoke_token(token: str) -> None:
    data = decode_token(token)
    with _lock:
        _revoked_jti.add(str(data["jti"]))


# ----- brute-force protection (in-memory, per e-mail) -----------------------
def register_login_failure(email: str) -> None:
    with _lock:
        _failures.setdefault(email, []).append(time.monotonic())


def clear_login_failures(email: str) -> None:
    with _lock:
        _failures.pop(email, None)


def is_login_locked(email: str) -> bool:
    window_start = time.monotonic() - settings.login_lock_seconds
    with _lock:
        recent = [t for t in _failures.get(email, []) if t >= window_start]
        _failures[email] = recent
        return len(recent) >= settings.max_login_failures


def reset_security_state() -> None:
    """Used by tests to start from a clean state."""
    with _lock:
        _failures.clear()
        _revoked_jti.clear()


# ----- dependencies ----------------------------------------------------------
_CREDENTIALS_ERROR = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Could not validate credentials",
    headers={"WWW-Authenticate": "Bearer"},
)


def get_optional_user(
    token: Annotated[str | None, Depends(oauth2_scheme)],
    db: Annotated[Session, Depends(get_db)],
) -> User | None:
    if not token:
        return None
    try:
        data = decode_token(token)
    except jwt.PyJWTError:
        raise _CREDENTIALS_ERROR from None
    user = db.get(User, int(str(data["sub"])))
    if user is None or not user.is_active:
        raise _CREDENTIALS_ERROR
    _ = user.role.name  # load the role now ...
    db.commit()  # ... and end the read transaction: the connection goes back to the pool before the endpoint
    # waits for a worker thread (BUG-003). expire_on_commit=False keeps ``user`` usable afterwards.
    return user


def get_current_user(user: Annotated[User | None, Depends(get_optional_user)]) -> User:
    if user is None:
        raise _CREDENTIALS_ERROR
    return user


def require_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    if user.role.name != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(require_admin)]
OptionalUser = Annotated[User | None, Depends(get_optional_user)]
DbSession = Annotated[Session, Depends(get_db)]
