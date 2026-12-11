"""Practice 3 — System test: full user journey from registration to booking (API level)."""

from datetime import date, timedelta

import pytest

from tests.conftest import STRONG_PASSWORD, unique_email

pytestmark = [pytest.mark.system, pytest.mark.smoke]


def test_full_journey_register_to_cancel(client) -> None:
    email = unique_email("journey")
    # 1. register
    reg = client.post(
        "/api/auth/register", json={"email": email, "password": STRONG_PASSWORD, "full_name": "Journey User"}
    )
    assert reg.status_code == 201
    # 2. verify e-mail
    assert client.post("/api/auth/verify-email", json={"token": reg.json()["verification_token"]}).status_code == 200
    # 3. login
    token = client.post("/api/auth/login", json={"email": email, "password": STRONG_PASSWORD}).json()["access_token"]
    h = {"Authorization": f"Bearer {token}"}
    # 4. search hotels in Burabay with dates
    ci = date.today() + timedelta(days=330)
    co = ci + timedelta(days=3)
    found = client.get(
        "/api/hotels",
        params={"city": "burabay", "check_in": str(ci), "check_out": str(co), "guests": 2, "available_only": True},
    ).json()
    assert found["total"] >= 1
    hotel = client.get(
        f"/api/hotels/{found['items'][0]['id']}", params={"check_in": str(ci), "check_out": str(co)}
    ).json()
    room = next(r for r in hotel["rooms"] if r["available"] and r["capacity"] >= 2)
    # 5. quote with promo
    q = client.post(
        "/api/bookings/quote",
        json={"room_id": room["id"], "check_in": str(ci), "check_out": str(co), "guests": 2, "promo_code": "QONAQ10"},
    ).json()
    assert q["discount_percent"] == 10
    # 6. book
    b = client.post(
        "/api/bookings",
        headers=h,
        json={"room_id": room["id"], "check_in": str(ci), "check_out": str(co), "guests": 2, "promo_code": "QONAQ10"},
    )
    assert b.status_code == 201 and b.json()["total_amount"] == q["total_amount"]
    bid = b.json()["id"]
    # 7. pay (test mode)
    assert (
        client.post(f"/api/bookings/{bid}/pay", headers=h, json={"scenario": "success"}).json()["status"] == "succeeded"
    )
    # 8. PDF confirmation
    pdf = client.get(f"/api/bookings/{bid}/confirmation.pdf", headers=h)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    # 9. favorites + history
    assert client.post(f"/api/favorites/{hotel['id']}", headers=h).status_code == 201
    assert any(x["id"] == bid for x in client.get("/api/bookings?scope=active", headers=h).json())
    # 10. review after confirmed stay
    assert (
        client.post(
            f"/api/hotels/{hotel['id']}/reviews", headers=h, json={"rating": 9, "comment": "Керемет!"}
        ).status_code
        == 201
    )
    # 11. cancel
    assert client.post(f"/api/bookings/{bid}/cancel", headers=h).json()["status"] == "cancelled"
    assert any(x["id"] == bid for x in client.get("/api/bookings?scope=history", headers=h).json())
