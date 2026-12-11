"""Practice 6 — Mock and Stub examples on real QonaqHub code."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import jwt
import pytest

from app import security
from app.services import booking_service
from app.services.pricing import BookingRuleError

pytestmark = pytest.mark.unit


def test_pay_booking_success_with_mock_session() -> None:
    """Mock: the DB session is replaced, we verify interactions (add/flush calls)."""
    db = MagicMock()
    booking = SimpleNamespace(id=7, status="pending", total_amount=Decimal("50000"))
    payment = booking_service.pay_booking(db, booking, "success")  # type: ignore[arg-type]
    assert payment.status == "succeeded"
    assert booking.status == "confirmed"
    db.add.assert_called_once()
    assert db.flush.call_count >= 1


def test_pay_booking_declined_keeps_pending() -> None:
    db = MagicMock()
    booking = SimpleNamespace(id=8, status="pending", total_amount=Decimal("10"))
    payment = booking_service.pay_booking(db, booking, "declined")  # type: ignore[arg-type]
    assert payment.status == "failed"
    assert booking.status == "pending"


def test_pay_non_pending_raises() -> None:
    with pytest.raises(BookingRuleError):
        booking_service.pay_booking(MagicMock(), SimpleNamespace(status="cancelled"), "success")  # type: ignore[arg-type]


def test_quote_with_stubbed_promo_lookup() -> None:
    """Stub: find_promo returns a canned answer, no database needed."""
    room = SimpleNamespace(price_per_night=Decimal("20000"), capacity=2)
    with patch.object(booking_service, "find_promo", return_value=None) as stub:
        q = booking_service.quote(
            MagicMock(),
            room,  # type: ignore[arg-type]
            check_in=date(2027, 5, 1),
            check_out=date(2027, 5, 3),
            guests=2,
            promo_code=None,
            today=date(2027, 4, 1),
        )
    stub.assert_called_once()
    assert q.total_amount == Decimal("40000.00")


def test_jwt_roundtrip_with_stub_user() -> None:
    user = SimpleNamespace(id=42, role=SimpleNamespace(name="user"))
    token = security.create_access_token(user)  # type: ignore[arg-type]
    data = security.decode_token(token)
    assert data["sub"] == "42" and data["role"] == "user"


def test_revoked_token_rejected() -> None:
    token = security.create_access_token(SimpleNamespace(id=1, role=SimpleNamespace(name="user")))  # type: ignore[arg-type]
    security.revoke_token(token)
    with pytest.raises(jwt.InvalidTokenError):
        security.decode_token(token)


def test_password_hash_is_salted_and_verifiable() -> None:
    h1, h2 = security.hash_password("Qonaq2026"), security.hash_password("Qonaq2026")
    assert h1 != h2
    assert security.verify_password("Qonaq2026", h1)
    assert not security.verify_password("wrong", h1)
    assert not security.verify_password("x", "garbage")


def test_login_lock_after_five_failures() -> None:
    for _ in range(5):
        security.register_login_failure("lock@test.kz")
    assert security.is_login_locked("lock@test.kz")
    security.clear_login_failures("lock@test.kz")
    assert not security.is_login_locked("lock@test.kz")
