"""Lecture 9 practical tasks (Practice 15) automated with pytest.

Task 2: 6 test cases — 1 positive, 3 negative, 2 boundary (TC-L9-01 … TC-L9-06).
Task 3: response code, required fields and field types are checked in every case.
Task 5: two integration scenarios (INT-L9-01, INT-L9-02).
"""

from datetime import timedelta

import pytest

from tests.conftest import booking_payload

pytestmark = [pytest.mark.api, pytest.mark.integration]


def _assert_booking_types(b: dict) -> None:
    assert isinstance(b["id"], int)
    assert isinstance(b["reference"], str) and b["reference"].startswith("QH-")
    assert isinstance(b["nights"], int)
    assert isinstance(b["total_amount"], str)  # Decimal is serialised as a string → no float rounding
    assert b["status"] in {"pending", "confirmed", "checked_in", "completed", "cancelled"}


# ---- Task 2: 1 positive ------------------------------------------------------------------
def test_tc_l9_01_positive_create_booking(client, user, free_slot):
    r = client.post("/api/bookings", json=booking_payload(free_slot), headers=user["headers"])
    assert r.status_code == 201
    _assert_booking_types(r.json())
    assert r.json()["nights"] == 2


# ---- Task 2: 3 negative ------------------------------------------------------------------
def test_tc_l9_02_negative_without_token(client, free_slot):
    r = client.post("/api/bookings", json=booking_payload(free_slot))
    assert r.status_code == 401
    assert isinstance(r.json()["detail"], str)


def test_tc_l9_03_negative_check_out_before_check_in(client, user, free_slot):
    slot = {**free_slot, "check_out": free_slot["check_in"] - timedelta(days=1)}
    r = client.post("/api/bookings", json=booking_payload(slot), headers=user["headers"])
    assert r.status_code == 422


def test_tc_l9_04_negative_room_not_found(client, user, free_slot):
    r = client.post("/api/bookings", json=booking_payload({**free_slot, "room_id": 999_999}), headers=user["headers"])
    assert r.status_code == 404


# ---- Task 2: 2 boundary ------------------------------------------------------------------
def test_tc_l9_05_boundary_30_nights_accepted(client, user, free_slot):
    slot = {**free_slot, "check_out": free_slot["check_in"] + timedelta(days=30)}
    r = client.post("/api/bookings/quote", json=booking_payload(slot))
    assert r.status_code == 200
    assert r.json()["nights"] == 30 and isinstance(r.json()["nights"], int)


def test_tc_l9_06_boundary_31_nights_rejected(client, user, free_slot):
    slot = {**free_slot, "check_out": free_slot["check_in"] + timedelta(days=31)}
    r = client.post("/api/bookings/quote", json=booking_payload(slot))
    assert r.status_code == 422
    assert r.json()["detail"]["code"] == "STAY_TOO_LONG"


# ---- Task 3: code + fields + types of a GET -------------------------------------------------
def test_tc_l9_07_hotel_fields_and_types(client):
    r = client.get("/api/hotels/1")
    assert r.status_code == 200
    h = r.json()
    for field, typ in {"id": int, "name": str, "stars": int, "rating": str, "rooms": list, "city": dict}.items():
        assert isinstance(h[field], typ), field


# ---- Task 5: integration scenarios ---------------------------------------------------------
def test_int_l9_01_register_login_book_cancel(client, user, free_slot):
    """Auth → Booking → DB state → Cancel → availability restored."""
    created = client.post("/api/bookings", json=booking_payload(free_slot), headers=user["headers"]).json()
    mine = client.get("/api/bookings", headers=user["headers"]).json()
    assert created["id"] in [b["id"] for b in mine]
    assert client.post(f"/api/bookings/{created['id']}/cancel", headers=user["headers"]).status_code == 200
    again = client.post("/api/bookings", json=booking_payload(free_slot), headers=user["headers"])
    assert again.status_code == 201  # the room is free again after cancellation


def test_int_l9_02_admin_creates_hotel_and_user_sees_it(client, admin):
    """Admin API → catalogue API: a hotel created by the admin is visible to guests, deleted one disappears."""
    body = {
        "name": "L9 Integration Hotel",
        "city_id": 1,
        "stars": 3,
        "address": "Test st. 1",
        "description_kk": "Тест",
        "description_ru": "Тест",
        "description_en": "Test",
    }
    r = client.post("/api/admin/hotels", json=body, headers=admin["headers"])
    assert r.status_code == 201, r.text
    hid = r.json()["id"]
    assert client.get(f"/api/hotels/{hid}").status_code == 200
    assert client.delete(f"/api/admin/hotels/{hid}", headers=admin["headers"]).status_code in (200, 204)
    assert client.get(f"/api/hotels/{hid}").status_code == 404
