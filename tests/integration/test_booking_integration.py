"""Practice 3 — Integration: booking service + API + PostgreSQL."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select, text

from app.db import SessionLocal
from app.main import app
from app.models import Booking, Payment
from app.services import booking_service
from app.services.booking_service import ConflictError
from tests.conftest import booking_payload, register_user

pytestmark = pytest.mark.integration


def test_create_booking_persists_in_postgres(client, user, free_slot) -> None:
    r = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot, guests=1))
    assert r.status_code == 201, r.text
    body = r.json()
    with SessionLocal() as db:
        row = db.get(Booking, body["id"])
        assert row is not None and row.status == "pending" and row.nights == 2
        assert str(row.total_amount) == body["total_amount"]


def test_double_booking_rejected_by_api(client, user, other_user, free_slot) -> None:
    assert client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).status_code == 201
    r = client.post("/api/bookings", headers=other_user["headers"], json=booking_payload(free_slot))
    assert r.status_code == 409


def test_back_to_back_booking_allowed(client, user, free_slot) -> None:
    assert client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).status_code == 201
    nxt = {"check_in": str(free_slot["check_out"]), "check_out": str(free_slot["check_out"] + timedelta(days=1))}
    assert (
        client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot, **nxt)).status_code == 201
    )


def test_database_exclusion_constraint_blocks_overlap(free_slot) -> None:
    """Even raw SQL bypassing the application cannot create an overlapping active booking."""
    ci = free_slot["check_in"]
    with SessionLocal() as db:
        sql = text(
            "INSERT INTO bookings (reference,user_id,room_id,hotel_id,check_in,check_out,guests,nights,base_amount,"
            "discount_percent,discount_amount,total_amount,status,special_requests) "
            "SELECT :ref, 1, r.id, r.hotel_id, :ci, :co, 1, 2, 1, 0, 0, 1, 'confirmed', ''"
            " FROM rooms r WHERE r.id=:room"
        )
        db.execute(
            sql, {"ref": "QH-RAW1" + str(ci.day), "ci": ci, "co": ci + timedelta(days=2), "room": free_slot["room_id"]}
        )
        db.commit()
        with pytest.raises(Exception, match="ex_bookings_no_overlap"):
            db.execute(
                sql,
                {
                    "ref": "QH-RAW2" + str(ci.day),
                    "ci": ci + timedelta(days=1),
                    "co": ci + timedelta(days=3),
                    "room": free_slot["room_id"],
                },
            )
            db.commit()
        db.rollback()


def test_concurrent_requests_only_one_wins(free_slot) -> None:
    """10 threads try to book the same room at the same moment — exactly one must succeed."""
    with TestClient(app) as c:
        users = [register_user(c) for _ in range(10)]
    barrier = Barrier(10)

    def attempt(u: dict) -> int:
        with TestClient(app) as c:
            barrier.wait()
            return c.post("/api/bookings", headers=u["headers"], json=booking_payload(free_slot)).status_code

    with ThreadPoolExecutor(max_workers=10) as pool:
        codes = list(pool.map(attempt, users))
    assert codes.count(201) == 1
    assert codes.count(409) == 9


def test_concurrent_service_calls(free_slot) -> None:
    barrier = Barrier(5)

    def attempt(_: int) -> str:
        with SessionLocal() as db:
            barrier.wait()
            try:
                booking_service.create_booking(
                    db,
                    user_id=2,
                    room_id=free_slot["room_id"],
                    check_in=free_slot["check_in"],
                    check_out=free_slot["check_out"],
                    guests=1,
                    promo_code=None,
                    special_requests="",
                    today=date.today(),
                )
                db.commit()
                return "ok"
            except ConflictError:
                db.rollback()
                return "conflict"

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(attempt, range(5)))
    assert results.count("ok") == 1


def test_modify_booking_recalculates_price(client, user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    new_out = free_slot["check_in"] + timedelta(days=7)
    r = client.put(
        f"/api/bookings/{b['id']}",
        headers=user["headers"],
        json={"check_in": str(free_slot["check_in"]), "check_out": str(new_out), "guests": 1},
    )
    assert r.status_code == 200
    assert r.json()["nights"] == 7 and r.json()["discount_percent"] == 5


def test_cancel_confirmed_booking_creates_refund(client, user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    assert (
        client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={"scenario": "success"}).status_code
        == 200
    )
    r = client.post(f"/api/bookings/{b['id']}/cancel", headers=user["headers"])
    assert r.status_code == 200 and r.json()["status"] == "cancelled"
    with SessionLocal() as db:
        statuses = sorted(p.status for p in db.scalars(select(Payment).where(Payment.booking_id == b["id"])))
    assert statuses == ["refunded", "succeeded"]


def test_cancelled_room_becomes_available_again(client, user, other_user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    client.post(f"/api/bookings/{b['id']}/cancel", headers=user["headers"])
    assert (
        client.post("/api/bookings", headers=other_user["headers"], json=booking_payload(free_slot)).status_code == 201
    )


def test_availability_endpoint_reflects_booking(client, user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    rooms = client.get(
        f"/api/hotels/{b['hotel_id']}/availability",
        params={"check_in": str(free_slot["check_in"]), "check_out": str(free_slot["check_out"])},
    ).json()
    assert next(r for r in rooms if r["id"] == free_slot["room_id"])["available"] is False


def test_declined_payment_keeps_pending(client, user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    r = client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={"scenario": "declined"})
    assert r.status_code == 402
    assert client.get(f"/api/bookings/{b['id']}", headers=user["headers"]).json()["status"] == "pending"


def test_bug004_review_requires_actual_stay(client, user, admin, free_slot):
    """BUG-004 regression (FR-14): a future confirmed booking is NOT enough to review the hotel."""
    from tests.conftest import booking_payload

    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={"scenario": "success"})
    body = {"rating": 8, "comment": "before arrival"}
    assert client.post(f"/api/hotels/{b['hotel_id']}/reviews", headers=user["headers"], json=body).status_code == 403
    client.patch(f"/api/admin/bookings/{b['id']}/status", headers=admin["headers"], json={"status": "checked_in"})
    assert client.post(f"/api/hotels/{b['hotel_id']}/reviews", headers=user["headers"], json=body).status_code == 201
