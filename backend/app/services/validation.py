"""Input validation helpers for registration and profile data."""

from __future__ import annotations

import re

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128
_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_PHONE_RE = re.compile(r"^\+?[0-9 ()-]{10,20}$")


def normalize_email(email: str) -> str:
    return email.strip().lower()


def is_valid_email(email: str) -> bool:
    return bool(_EMAIL_RE.match(normalize_email(email))) and len(email) <= 254


def password_problems(password: str) -> list[str]:
    """Return a list of rule codes the password violates (empty list = strong)."""
    problems: list[str] = []
    if len(password) < PASSWORD_MIN_LENGTH:
        problems.append("TOO_SHORT")
    if len(password) > PASSWORD_MAX_LENGTH:
        problems.append("TOO_LONG")
    if not any(ch.isupper() for ch in password):
        problems.append("NO_UPPERCASE")
    if not any(ch.islower() for ch in password):
        problems.append("NO_LOWERCASE")
    if not any(ch.isdigit() for ch in password):
        problems.append("NO_DIGIT")
    return problems


def is_valid_phone(phone: str) -> bool:
    return bool(_PHONE_RE.match(phone))
