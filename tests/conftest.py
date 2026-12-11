"""Shared pytest fixtures.

Tests run against an isolated PostgreSQL database (qonaqhub_test) which is
migrated with Alembic and seeded with the same demo data as production.
The demo database (qonaqhub) is never touched by tests.
"""

from __future__ import annotations

import itertools
import os
import uuid
from collections.abc import Iterator
from datetime import date, timedelta
from typing import Any

import pytest

os.environ["DATABASE_URL"] = os.environ.get(
    "TEST_DATABASE_URL", "postgresql+psycopg://qonaq:qonaq_local_dev@localhost:5442/qonaqhub_test"
)
os.environ.setdefault("JWT_SECRET", "test-secret-" + "x" * 40)
os.environ["PASSWORD_HASH_ITERATIONS"] = "1000"  # fast hashing in tests only
os.environ["DEMO_RETURN_VERIFICATION_TOKEN"] = "true"

from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app.db import SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.security import reset_security_state  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRONG_PASSWORD = "Qonaq2026Test"

_room_counter = itertools.count(1)
_date_counter = itertools.count(0)


@pytest.fixture(scope="session", autouse=True)
def database() -> Iterator[None]:
    """Reset schema, run migrations and seed demo data once per test session."""
    with engine.begin() as conn:
        conn.execute(text("DROP SCHEMA public CASCADE; CREATE SCHEMA public"))
    cfg = Config(os.path.join(ROOT, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(ROOT, "migrations"))
    os.environ["ALEMBIC_URL"] = os.environ["DATABASE_URL"]
    command.upgrade(cfg, "head")
    from seed_data.seed import seed

    with SessionLocal() as db:
        seed(db)
    yield


@pytest.fixture(autouse=True)
def _clean_security_state() -> None:
    reset_security_state()


@pytest.fixture
def client() -> Iterator[TestClient]:
    with TestClient(app) as c:
        yield c


def unique_email(prefix: str = "user") -> str:
    return f"{prefix}.{uuid.uuid4().hex[:10]}@test.qonaqhub.kz"


def register_user(client: TestClient, *, verify: bool = True, email: str | None = None) -> dict[str, Any]:
    email = email or unique_email()
    r = client.post("/api/auth/register", json={"email": email, "password": STRONG_PASSWORD, "full_name": "Test User"})
    assert r.status_code == 201, r.text
    body = r.json()
    if verify:
        assert client.post("/api/auth/verify-email", json={"token": body["verification_token"]}).status_code == 200
    token = client.post("/api/auth/login", json={"email": email, "password": STRONG_PASSWORD}).json()["access_token"]
    return {"email": email, "token": token, "id": body["user"]["id"], "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
def user(client: TestClient) -> dict[str, Any]:
    return register_user(client)


@pytest.fixture
def other_user(client: TestClient) -> dict[str, Any]:
    return register_user(client)


@pytest.fixture
def admin(client: TestClient) -> dict[str, Any]:
    r = client.post("/api/auth/login", json={"email": "admin@qonaqhub.kz", "password": "QonaqAdmin2026!"})
    token = r.json()["access_token"]
    return {"token": token, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
def free_slot() -> dict[str, Any]:
    """A room id and a far-future date window not used by seed data or other tests."""
    room_id = (next(_room_counter) * 7) % 170 + 1
    start = date.today() + timedelta(days=120 + next(_date_counter) * 3 % 200)
    return {"room_id": room_id, "check_in": start, "check_out": start + timedelta(days=2)}


def booking_payload(slot: dict[str, Any], **overrides: Any) -> dict[str, Any]:
    data = {
        "room_id": slot["room_id"],
        "check_in": str(slot["check_in"]),
        "check_out": str(slot["check_out"]),
        "guests": 1,
    }
    data.update(overrides)
    return data
