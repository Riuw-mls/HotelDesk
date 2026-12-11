"""Practice 3 — Integration: auth API + PostgreSQL + JWT."""

import pytest
from sqlalchemy import select

from app.db import SessionLocal
from app.models import AuditLog, User
from tests.conftest import STRONG_PASSWORD, register_user, unique_email

pytestmark = pytest.mark.integration


def test_register_persists_hashed_password(client) -> None:
    email = unique_email()
    r = client.post(
        "/api/auth/register", json={"email": email, "password": STRONG_PASSWORD, "full_name": "Integration"}
    )
    assert r.status_code == 201
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))
        assert user is not None
        assert user.password_hash.startswith("pbkdf2_sha256$")
        assert STRONG_PASSWORD not in user.password_hash
        assert user.email_verified is False


def test_duplicate_email_conflict(client, user) -> None:
    r = client.post(
        "/api/auth/register", json={"email": user["email"], "password": STRONG_PASSWORD, "full_name": "Dup"}
    )
    assert r.status_code == 409


def test_login_and_me(client, user) -> None:
    me = client.get("/api/auth/me", headers=user["headers"])
    assert me.status_code == 200 and me.json()["email"] == user["email"]


def test_wrong_password_is_logged_in_audit(client, user) -> None:
    assert client.post("/api/auth/login", json={"email": user["email"], "password": "Wrong12345"}).status_code == 401
    with SessionLocal() as db:
        log = db.scalar(select(AuditLog).where(AuditLog.action == "auth.login_failed").order_by(AuditLog.id.desc()))
        assert log is not None and log.details["email"] == user["email"]


def test_logout_revokes_token(client) -> None:
    u = register_user(client)
    assert client.post("/api/auth/logout", headers=u["headers"]).status_code == 204
    assert client.get("/api/auth/me", headers=u["headers"]).status_code == 401


def test_unverified_user_cannot_book(client, free_slot) -> None:
    u = register_user(client, verify=False)
    r = client.post(
        "/api/bookings",
        headers=u["headers"],
        json={
            "room_id": free_slot["room_id"],
            "check_in": str(free_slot["check_in"]),
            "check_out": str(free_slot["check_out"]),
            "guests": 1,
        },
    )
    assert r.status_code == 403
