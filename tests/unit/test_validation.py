"""Unit tests of registration input validation."""

import pytest
from pydantic import ValidationError

from app.schemas import RegisterIn
from app.services.validation import is_valid_email, is_valid_phone, normalize_email, password_problems

pytestmark = pytest.mark.unit


@pytest.mark.parametrize("email", ["a@b.kz", "first.last+tag@qonaqhub.kz", "USER@MAIL.COM"])
def test_valid_emails(email: str) -> None:
    assert is_valid_email(email)


@pytest.mark.parametrize("email", ["", "plain", "a@b", "a@@b.kz", "a b@c.kz", "x@y.z"])
def test_invalid_emails(email: str) -> None:
    assert not is_valid_email(email)


def test_normalize_email() -> None:
    assert normalize_email("  Aigerim@QonaqHub.KZ ") == "aigerim@qonaqhub.kz"


@pytest.mark.parametrize(
    ("password", "problems"),
    [
        ("Qonaq2026", []),
        ("Short1A", ["TOO_SHORT"]),
        ("alllowercase1", ["NO_UPPERCASE"]),
        ("ALLUPPERCASE1", ["NO_LOWERCASE"]),
        ("NoDigitsHere", ["NO_DIGIT"]),
        ("A" * 120 + "a1" + "x" * 10, ["TOO_LONG"]),
    ],
)
def test_password_rules(password: str, problems: list[str]) -> None:
    assert password_problems(password) == problems


def test_phone_validation() -> None:
    assert is_valid_phone("+7 701 123 45 67")
    assert not is_valid_phone("call me")


def test_register_schema_rejects_html_in_name() -> None:
    with pytest.raises(ValidationError):
        RegisterIn(email="a@b.kz", password="Qonaq2026", full_name="<script>alert(1)</script>")


def test_register_schema_normalizes_email() -> None:
    data = RegisterIn(email="  A@B.KZ", password="Qonaq2026", full_name="Test")
    assert data.email == "a@b.kz"
