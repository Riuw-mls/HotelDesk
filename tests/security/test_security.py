"""Practice 12 — Security tests mapped to OWASP Top 10 (2021)."""

import base64
import json
from datetime import UTC, datetime, timedelta

import jwt
import pytest

from tests.conftest import STRONG_PASSWORD, booking_payload, register_user

pytestmark = pytest.mark.security


# A01 Broken Access Control ------------------------------------------------
@pytest.mark.parametrize(
    "path", ["/api/admin/stats", "/api/admin/users", "/api/admin/bookings", "/api/admin/audit-logs"]
)
def test_a01_user_cannot_access_admin(client, user, path):
    assert client.get(path, headers=user["headers"]).status_code == 403


@pytest.mark.parametrize("path", ["/api/admin/stats", "/api/bookings", "/api/favorites", "/api/auth/me"])
def test_a01_anonymous_gets_401(client, path):
    assert client.get(path).status_code == 401


def test_a01_idor_foreign_booking(client, user, other_user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    h = other_user["headers"]
    assert client.get(f"/api/bookings/{b['id']}", headers=h).status_code == 404
    assert client.post(f"/api/bookings/{b['id']}/cancel", headers=h).status_code == 404
    assert client.post(f"/api/bookings/{b['id']}/pay", headers=h, json={}).status_code == 404
    assert client.get(f"/api/bookings/{b['id']}/confirmation.pdf", headers=h).status_code == 404


def test_a01_user_cannot_change_booking_status(client, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    r = client.patch(f"/api/admin/bookings/{b['id']}/status", headers=user["headers"], json={"status": "completed"})
    assert r.status_code == 403


def test_a01_mass_assignment_role_ignored(client, user):
    r = client.patch(
        "/api/users/me", headers=user["headers"], json={"role": "admin", "email_verified": True, "full_name": "Hacker"}
    )
    assert r.status_code == 200 and r.json()["role"] == "user"


# A02 Cryptographic failures / password storage -----------------------------
def test_a02_password_never_returned(client, user):
    body = client.get("/api/auth/me", headers=user["headers"]).text
    assert "password" not in body and STRONG_PASSWORD not in body


# A03 Injection -------------------------------------------------------------
@pytest.mark.parametrize("payload", ["' OR 1=1 --", "'; DROP TABLE hotels; --", '" OR ""="'])
def test_a03_sql_injection_in_search(client, payload):
    r = client.get("/api/hotels", params={"q": payload})
    assert r.status_code == 200 and r.json()["total"] == 0
    assert client.get("/api/hotels").json()["total"] >= 30  # table still exists


def test_a03_sql_injection_in_login(client):
    r = client.post("/api/auth/login", json={"email": "admin@qonaqhub.kz' --", "password": "x"})
    assert r.status_code == 401


def test_a03_sqli_in_city_filter(client):
    assert client.get("/api/hotels", params={"city": "astana' OR '1'='1"}).json()["total"] == 0


def test_a03_xss_in_name_rejected(client):
    r = client.post(
        "/api/auth/register",
        json={"email": "xss@test.kz", "password": STRONG_PASSWORD, "full_name": "<img src=x onerror=alert(1)>"},
    )
    assert r.status_code == 422


def test_a03_xss_review_stored_as_text_and_json_escaped(client, user, admin, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={"scenario": "success"})
    client.patch(f"/api/admin/bookings/{b['id']}/status", headers=admin["headers"], json={"status": "checked_in"})
    r = client.post(
        f"/api/hotels/{b['hotel_id']}/reviews",
        headers=user["headers"],
        json={"rating": 5, "comment": "<script>alert(1)</script>"},
    )
    assert r.status_code == 201
    assert r.headers["content-type"].startswith("application/json")  # React renders it as text, never as HTML


# A04 Insecure design: business rules enforced on server -------------------
def test_a04_cannot_pay_twice(client, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    assert client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={}).status_code == 200
    assert client.post(f"/api/bookings/{b['id']}/pay", headers=user["headers"], json={}).status_code == 409


def test_a04_negative_price_rejected(client, admin):
    r = client.post(
        "/api/admin/rooms",
        headers=admin["headers"],
        json={"hotel_id": 1, "room_type_code": "standard", "number": "X1", "capacity": 2, "price_per_night": "-5"},
    )
    assert r.status_code == 422


# A05 Security misconfiguration ----------------------------------------------
def test_a05_security_headers(client):
    h = client.get("/api/hotels").headers
    assert h["x-content-type-options"] == "nosniff"
    assert h["x-frame-options"] == "DENY"
    assert "default-src 'none'" in h["content-security-policy"]


def test_a05_cors_does_not_allow_foreign_origin(client):
    r = client.get("/api/hotels", headers={"Origin": "https://evil.example"})
    assert r.headers.get("access-control-allow-origin") is None


def test_a05_no_stack_trace_on_error(client):
    r = client.get("/api/hotels/1/availability", params={"check_in": "not-a-date", "check_out": "x"})
    assert r.status_code == 422 and "Traceback" not in r.text


# A07 Identification & authentication failures ------------------------------
def test_a07_bruteforce_lockout(client, user):
    for _ in range(5):
        client.post("/api/auth/login", json={"email": user["email"], "password": "Wrong12345"})
    r = client.post("/api/auth/login", json={"email": user["email"], "password": STRONG_PASSWORD})
    assert r.status_code == 429


def test_a07_same_error_for_unknown_and_wrong_password(client, user):
    a = client.post("/api/auth/login", json={"email": "nobody@x.kz", "password": "Wrong12345"}).json()
    b = client.post("/api/auth/login", json={"email": user["email"], "password": "Wrong12345"}).json()
    assert a == b


def test_a07_jwt_alg_none_rejected(client, user):
    header = base64.urlsafe_b64encode(json.dumps({"alg": "none", "typ": "JWT"}).encode()).rstrip(b"=").decode()
    payload = (
        base64.urlsafe_b64encode(
            json.dumps({"sub": "1", "role": "admin", "jti": "x", "iss": "qonaqhub", "exp": 9999999999}).encode()
        )
        .rstrip(b"=")
        .decode()
    )
    assert client.get("/api/admin/stats", headers={"Authorization": f"Bearer {header}.{payload}."}).status_code == 401


def test_a07_jwt_wrong_secret_rejected(client):
    forged = jwt.encode(
        {"sub": "1", "role": "admin", "jti": "x", "iss": "qonaqhub", "exp": datetime.now(UTC) + timedelta(hours=1)},
        "attacker-secret-" + "y" * 30,
        algorithm="HS256",
    )
    assert client.get("/api/admin/stats", headers={"Authorization": f"Bearer {forged}"}).status_code == 401


def test_a07_expired_jwt_rejected(client):
    import os

    expired = jwt.encode(
        {"sub": "1", "jti": "x", "iss": "qonaqhub", "exp": datetime.now(UTC) - timedelta(minutes=1)},
        os.environ["JWT_SECRET"],
        algorithm="HS256",
    )
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_a07_tampered_role_claim_rejected(client, user):
    head, body, sig = user["token"].split(".")
    data = json.loads(base64.urlsafe_b64decode(body + "=="))
    data["role"] = "admin"
    new_body = base64.urlsafe_b64encode(json.dumps(data).encode()).rstrip(b"=").decode()
    assert (
        client.get("/api/admin/stats", headers={"Authorization": f"Bearer {head}.{new_body}.{sig}"}).status_code == 401
    )


def test_a07_blocked_user_cannot_login(client, admin):
    u = register_user(client)
    client.patch(f"/api/admin/users/{u['id']}", headers=admin["headers"], json={"is_active": False})
    assert client.post("/api/auth/login", json={"email": u["email"], "password": STRONG_PASSWORD}).status_code == 401
    assert client.get("/api/auth/me", headers=u["headers"]).status_code == 401


# A09 Security logging ------------------------------------------------------
def test_a09_failed_logins_visible_to_admin(client, admin, user):
    client.post("/api/auth/login", json={"email": user["email"], "password": "Wrong12345"})
    logs = client.get("/api/admin/audit-logs", params={"action": "auth.login_failed"}, headers=admin["headers"]).json()
    assert any(log["details"].get("email") == user["email"] for log in logs)
