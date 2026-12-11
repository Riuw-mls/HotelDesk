"""Practice 3 — Acceptance tests: each test = one business acceptance criterion (AC)."""

from datetime import date, timedelta

import pytest

from tests.conftest import booking_payload

pytestmark = pytest.mark.acceptance


def test_ac01_catalog_has_8_cities_and_30_plus_hotels(client) -> None:
    cities = client.get("/api/cities").json()
    assert {c["slug"] for c in cities} >= {
        "astana",
        "almaty",
        "shymkent",
        "aktau",
        "turkestan",
        "karaganda",
        "kokshetau",
        "burabay",
    }
    assert client.get("/api/hotels", params={"page_size": 50}).json()["total"] >= 30


def test_ac02_guest_can_search_without_account(client) -> None:
    assert client.get("/api/hotels", params={"city": "almaty"}).status_code == 200


def test_ac03_guest_cannot_book(client, free_slot) -> None:
    assert client.post("/api/bookings", json=booking_payload(free_slot)).status_code == 401


def test_ac04_price_is_calculated_automatically(client, user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    hotel = client.get(f"/api/hotels/{b['hotel_id']}").json()
    price = next(r["price_per_night"] for r in hotel["rooms"] if r["id"] == free_slot["room_id"])
    assert float(b["total_amount"]) == float(price) * 2


@pytest.mark.parametrize(("nights", "status"), [(30, 201), (31, 422)])
def test_ac05_stay_limited_to_30_nights(client, user, free_slot, nights, status) -> None:
    co = free_slot["check_in"] + timedelta(days=nights)
    payload = booking_payload(free_slot, check_out=str(co), room_id=(free_slot["room_id"] + 3) % 170 + 1)
    assert client.post("/api/bookings", headers=user["headers"], json=payload).status_code == status


def test_ac06_no_double_booking(client, user, other_user, free_slot) -> None:
    client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot))
    assert (
        client.post("/api/bookings", headers=other_user["headers"], json=booking_payload(free_slot)).status_code == 409
    )


def test_ac07_user_sees_only_own_bookings(client, user, other_user, free_slot) -> None:
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    assert all(
        x["user_id"] == other_user["id"] for x in client.get("/api/bookings", headers=other_user["headers"]).json()
    )
    assert client.get(f"/api/bookings/{b['id']}", headers=other_user["headers"]).status_code == 404


def test_ac08_admin_sees_statistics(client, admin) -> None:
    s = client.get("/api/admin/stats", headers=admin["headers"]).json()
    assert s["hotels"] >= 30 and s["bookings"] > 0


def test_ac09_past_dates_rejected(client, user, free_slot) -> None:
    past = date.today() - timedelta(days=3)
    r = client.post(
        "/api/bookings",
        headers=user["headers"],
        json=booking_payload(free_slot, check_in=str(past), check_out=str(past + timedelta(days=2))),
    )
    assert r.status_code == 422 and r.json()["detail"]["code"] == "CHECK_IN_IN_PAST"


def test_ac10_three_languages_in_catalog(client) -> None:
    h = client.get("/api/hotels").json()["items"][0]
    assert h["description_kk"] and h["description_ru"] and h["description_en"]
