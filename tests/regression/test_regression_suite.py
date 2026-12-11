"""Practice 13 — Regression suite with smoke / sanity / regression markers and priorities.

REG-001..REG-012 are the regression test cases referenced in the Test Case Repository.
"""

from datetime import timedelta

import pytest

from tests.conftest import booking_payload


@pytest.mark.smoke
@pytest.mark.p1
def test_reg001_api_alive(client):
    assert client.get("/api/health").status_code == 200


@pytest.mark.smoke
@pytest.mark.p1
def test_reg002_catalog_opens(client):
    assert client.get("/api/hotels").json()["total"] >= 30


@pytest.mark.smoke
@pytest.mark.p1
def test_reg003_login_works(client, user):
    assert client.get("/api/auth/me", headers=user["headers"]).status_code == 200


@pytest.mark.sanity
@pytest.mark.regression
@pytest.mark.p1
@pytest.mark.parametrize("nights", [1, 29, 30])
def test_reg004_max_stay_30_nights_accepted(client, user, free_slot, nights):
    """Guards the business rule MAX_NIGHTS = 30 (target of the controlled regression defect)."""
    room = (free_slot["room_id"] + nights) % 170 + 1
    co = free_slot["check_in"] + timedelta(days=nights)
    r = client.post(
        "/api/bookings", headers=user["headers"], json=booking_payload(free_slot, room_id=room, check_out=str(co))
    )
    assert r.status_code == 201, r.text


@pytest.mark.sanity
@pytest.mark.regression
@pytest.mark.p1
def test_reg005_31_nights_rejected(client, user, free_slot):
    co = free_slot["check_in"] + timedelta(days=31)
    assert (
        client.post(
            "/api/bookings", headers=user["headers"], json=booking_payload(free_slot, check_out=str(co))
        ).status_code
        == 422
    )


@pytest.mark.regression
@pytest.mark.p1
def test_reg006_double_booking_blocked(client, user, other_user, free_slot):
    client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot))
    assert (
        client.post("/api/bookings", headers=other_user["headers"], json=booking_payload(free_slot)).status_code == 409
    )


@pytest.mark.regression
@pytest.mark.p2
def test_reg007_price_calculation(client, free_slot):
    q = client.post("/api/bookings/quote", json=booking_payload(free_slot)).json()
    assert float(q["total_amount"]) == float(q["price_per_night"]) * 2


@pytest.mark.regression
@pytest.mark.p2
def test_reg008_promo_discount(client, free_slot):
    assert (
        client.post("/api/bookings/quote", json=booking_payload(free_slot, promo_code="QONAQ10")).json()[
            "discount_percent"
        ]
        == 10
    )


@pytest.mark.regression
@pytest.mark.p2
def test_reg009_cancel_booking(client, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    assert client.post(f"/api/bookings/{b['id']}/cancel", headers=user["headers"]).json()["status"] == "cancelled"


@pytest.mark.regression
@pytest.mark.p2
def test_reg010_admin_rbac(client, user):
    assert client.get("/api/admin/stats", headers=user["headers"]).status_code == 403


@pytest.mark.regression
@pytest.mark.p3
def test_reg011_filters_and_sorting(client):
    items = client.get("/api/hotels", params={"sort": "price_asc", "city": "almaty"}).json()["items"]
    assert [float(h["min_price"]) for h in items] == sorted(float(h["min_price"]) for h in items)


@pytest.mark.regression
@pytest.mark.p3
def test_reg012_pdf_confirmation(client, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={})
    assert client.get(f"/api/bookings/{b['id']}/confirmation.pdf", headers=user["headers"]).content[:4] == b"%PDF"
