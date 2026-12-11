"""Practice 9 — REST API testing: 40+ scenarios (status codes, bodies, headers, JSON Schema, time, auth, CRUD)."""

import time
from datetime import date, timedelta

import pytest
from jsonschema import validate

from tests.conftest import STRONG_PASSWORD, booking_payload, unique_email

pytestmark = pytest.mark.api

HOTEL_CARD_SCHEMA = {
    "type": "object",
    "required": ["id", "name", "stars", "rating", "city", "min_price", "amenities"],
    "properties": {
        "id": {"type": "integer"},
        "name": {"type": "string", "minLength": 2},
        "stars": {"type": "integer", "minimum": 1, "maximum": 5},
        "rating": {"type": "string"},
        "city": {"type": "object", "required": ["slug", "name_kk"]},
        "amenities": {"type": "array"},
    },
}
PAGE_SCHEMA = {
    "type": "object",
    "required": ["items", "total", "page", "page_size"],
    "properties": {"items": {"type": "array", "items": HOTEL_CARD_SCHEMA}, "total": {"type": "integer"}},
}
BOOKING_SCHEMA = {
    "type": "object",
    "required": ["id", "reference", "status", "nights", "total_amount", "check_in", "check_out"],
    "properties": {
        "reference": {"type": "string", "pattern": "^QH-"},
        "status": {"enum": ["pending", "confirmed", "checked_in", "completed", "cancelled"]},
        "nights": {"type": "integer", "minimum": 1, "maximum": 30},
    },
}
TOKEN_SCHEMA = {
    "type": "object",
    "required": ["access_token", "token_type", "expires_in", "user"],
    "properties": {"token_type": {"const": "bearer"}},
}


# ----------------------------------------------------------------- GET ---
def test_api01_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200 and r.json() == {"status": "ok", "database": "ok"}


def test_api02_cities_list(client):
    r = client.get("/api/cities")
    assert r.status_code == 200 and len(r.json()) == 8


def test_api03_hotels_schema(client):
    r = client.get("/api/hotels")
    assert r.status_code == 200
    validate(r.json(), PAGE_SCHEMA)


def test_api04_hotels_content_type_json(client):
    assert client.get("/api/hotels").headers["content-type"].startswith("application/json")


def test_api05_response_time_under_500ms(client):
    t = time.perf_counter()
    client.get("/api/hotels", params={"city": "astana"})
    assert (time.perf_counter() - t) < 0.5


@pytest.mark.parametrize(
    "city", ["astana", "almaty", "shymkent", "aktau", "turkestan", "karaganda", "kokshetau", "burabay"]
)
def test_api06_filter_by_city(client, city):
    items = client.get("/api/hotels", params={"city": city}).json()["items"]
    assert len(items) == 4 and all(h["city"]["slug"] == city for h in items)


def test_api07_filter_price_range(client):
    items = client.get("/api/hotels", params={"min_price": 20000, "max_price": 30000, "page_size": 50}).json()["items"]
    assert items and all(20000 <= float(h["min_price"]) <= 30000 for h in items)


def test_api08_filter_stars_multi(client):
    items = client.get("/api/hotels", params=[("stars", 5), ("stars", 4), ("page_size", 50)]).json()["items"]
    assert items and {h["stars"] for h in items} <= {4, 5}


def test_api09_filter_min_rating(client):
    items = client.get("/api/hotels", params={"min_rating": 8.5, "page_size": 50}).json()["items"]
    assert all(float(h["rating"]) >= 8.5 for h in items)


@pytest.mark.parametrize("flag", ["wifi", "parking", "pool"])
def test_api10_filter_amenities(client, flag):
    items = client.get("/api/hotels", params={flag: True, "page_size": 50}).json()["items"]
    assert items and all(any(a["code"] == flag for a in h["amenities"]) for h in items)


def test_api11_filter_breakfast(client):
    items = client.get("/api/hotels", params={"breakfast": True, "page_size": 50}).json()["items"]
    assert items and all(h["breakfast_included"] for h in items)


def test_api12_filter_room_type_suite(client):
    items = client.get("/api/hotels", params={"room_type": "suite", "page_size": 50}).json()["items"]
    assert items and all(h["stars"] >= 4 for h in items)


@pytest.mark.parametrize(
    ("sort", "key", "reverse"),
    [
        ("price_asc", "min_price", False),
        ("price_desc", "min_price", True),
        ("rating", "rating", True),
        ("popularity", "popularity", True),
    ],
)
def test_api13_sorting(client, sort, key, reverse):
    items = client.get("/api/hotels", params={"sort": sort, "page_size": 50}).json()["items"]
    values = [float(h[key]) for h in items]
    assert values == sorted(values, reverse=reverse)


def test_api14_pagination(client):
    p1 = client.get("/api/hotels", params={"page": 1, "page_size": 5}).json()
    p2 = client.get("/api/hotels", params={"page": 2, "page_size": 5}).json()
    assert len(p1["items"]) == 5 and {h["id"] for h in p1["items"]}.isdisjoint({h["id"] for h in p2["items"]})


def test_api15_invalid_sort_422(client):
    assert client.get("/api/hotels", params={"sort": "random"}).status_code == 422


def test_api16_page_size_too_big_422(client):
    assert client.get("/api/hotels", params={"page_size": 1000}).status_code == 422


def test_api17_hotel_detail(client):
    r = client.get("/api/hotels/1")
    assert r.status_code == 200 and r.json()["rooms"] and "house_rules" in r.json()


def test_api18_hotel_not_found(client):
    assert client.get("/api/hotels/99999").status_code == 404


def test_api19_hotel_id_wrong_type(client):
    assert client.get("/api/hotels/abc").status_code == 422


def test_api20_availability_invalid_dates(client):
    ci = date.today() + timedelta(days=10)
    r = client.get("/api/hotels/1/availability", params={"check_in": str(ci), "check_out": str(ci)})
    assert r.status_code == 422


def test_api21_offers_only_valid(client):
    codes = {o["code"] for o in client.get("/api/offers").json()}
    assert "QONAQ10" in codes and "EXPIRED5" not in codes and "DISABLED7" not in codes


def test_api22_featured(client):
    assert all(h["is_featured"] for h in client.get("/api/hotels/featured").json())


# ---------------------------------------------------------------- POST ---
def test_api23_register_201(client):
    r = client.post(
        "/api/auth/register", json={"email": unique_email(), "password": STRONG_PASSWORD, "full_name": "Api"}
    )
    assert r.status_code == 201 and "password" not in r.text.lower().replace("password_hash", "")


@pytest.mark.parametrize(
    ("payload", "field"),
    [
        ({"email": "bad", "password": STRONG_PASSWORD, "full_name": "X Y"}, "email"),
        ({"email": "ok@test.kz", "password": "weak", "full_name": "X Y"}, "password"),
        ({"email": "ok@test.kz", "password": STRONG_PASSWORD}, "full_name"),
    ],
)
def test_api24_register_validation_422(client, payload, field):
    r = client.post("/api/auth/register", json=payload)
    assert r.status_code == 422 and field in r.text


def test_api25_login_schema(client, user):
    r = client.post("/api/auth/login", json={"email": user["email"], "password": STRONG_PASSWORD})
    validate(r.json(), TOKEN_SCHEMA)


def test_api26_login_wrong_401(client, user):
    assert client.post("/api/auth/login", json={"email": user["email"], "password": "Nope12345"}).status_code == 401


def test_api27_oauth2_token_form(client, user):
    r = client.post("/api/auth/token", data={"username": user["email"], "password": STRONG_PASSWORD})
    assert r.status_code == 200


def test_api28_quote(client, free_slot):
    r = client.post("/api/bookings/quote", json=booking_payload(free_slot, promo_code="QONAQ10"))
    assert r.status_code == 200 and r.json()["promo_percent"] == 10 and r.json()["available"] is True


def test_api29_quote_unknown_promo(client, free_slot):
    r = client.post("/api/bookings/quote", json=booking_payload(free_slot, promo_code="NOPE"))
    assert r.status_code == 422 and r.json()["detail"]["code"] == "PROMO_NOT_FOUND"


def test_api30_quote_expired_promo(client, free_slot):
    assert (
        client.post("/api/bookings/quote", json=booking_payload(free_slot, promo_code="EXPIRED5")).json()["detail"][
            "code"
        ]
        == "PROMO_EXPIRED"
    )


def test_api31_create_booking_schema_and_headers(client, user, free_slot):
    r = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot))
    assert r.status_code == 201
    validate(r.json(), BOOKING_SCHEMA)
    assert r.headers["cache-control"] == "no-store"


def test_api32_booking_without_token_401(client, free_slot):
    r = client.post("/api/bookings", json=booking_payload(free_slot))
    assert r.status_code == 401 and r.headers["www-authenticate"] == "Bearer"


def test_api33_booking_capacity_exceeded(client, user, free_slot):
    r = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot, guests=8))
    assert r.status_code == 422


def test_api34_booking_unknown_room_404(client, user, free_slot):
    assert (
        client.post(
            "/api/bookings", headers=user["headers"], json=booking_payload(free_slot, room_id=999999)
        ).status_code
        == 404
    )


def test_api35_booking_missing_body_422(client, user):
    assert client.post("/api/bookings", headers=user["headers"], json={}).status_code == 422


# -------------------------------------------------------- PUT / PATCH / DELETE ---
def test_api36_put_booking(client, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    r = client.put(
        f"/api/bookings/{b['id']}",
        headers=user["headers"],
        json={
            "check_in": str(free_slot["check_in"]),
            "check_out": str(free_slot["check_in"] + timedelta(days=1)),
            "guests": 1,
        },
    )
    assert r.status_code == 200 and r.json()["nights"] == 1


def test_api37_patch_profile(client, user):
    r = client.patch(
        "/api/users/me", headers=user["headers"], json={"full_name": "Renamed User", "preferred_language": "ru"}
    )
    assert r.status_code == 200 and r.json()["full_name"] == "Renamed User"


def test_api38_favorites_crud(client, user):
    assert client.post("/api/favorites/3", headers=user["headers"]).status_code == 201
    assert any(h["id"] == 3 for h in client.get("/api/favorites", headers=user["headers"]).json())
    assert client.delete("/api/favorites/3", headers=user["headers"]).status_code == 204
    assert client.delete("/api/favorites/3", headers=user["headers"]).status_code == 404


def test_api39_admin_patch_booking_status(client, admin, user, free_slot):
    b = client.post("/api/bookings", headers=user["headers"], json=booking_payload(free_slot)).json()
    r = client.patch(f"/api/admin/bookings/{b['id']}/status", headers=admin["headers"], json={"status": "confirmed"})
    assert r.status_code == 200 and r.json()["status"] == "confirmed"
    bad = client.patch(f"/api/admin/bookings/{b['id']}/status", headers=admin["headers"], json={"status": "pending"})
    assert bad.status_code == 409


def test_api40_admin_hotel_crud(client, admin):
    created = client.post(
        "/api/admin/hotels",
        headers=admin["headers"],
        json={
            "city_id": 1,
            "name": f"API Test Hotel {unique_email()[:15]}",
            "stars": 3,
            "address": "Test st. 1",
            "amenity_codes": ["wifi"],
        },
    )
    assert created.status_code == 201
    hid = created.json()["id"]
    assert client.patch(f"/api/admin/hotels/{hid}", headers=admin["headers"], json={"stars": 4}).json()["stars"] == 4
    room = client.post(
        "/api/admin/rooms",
        headers=admin["headers"],
        json={"hotel_id": hid, "room_type_code": "standard", "number": "1", "capacity": 2, "price_per_night": "15000"},
    )
    assert room.status_code == 201
    assert (
        client.patch(
            f"/api/admin/rooms/{room.json()['id']}", headers=admin["headers"], json={"price_per_night": "16000"}
        ).status_code
        == 200
    )
    assert client.delete(f"/api/admin/rooms/{room.json()['id']}", headers=admin["headers"]).status_code == 204
    assert client.delete(f"/api/admin/hotels/{hid}", headers=admin["headers"]).status_code == 204
    assert client.get(f"/api/hotels/{hid}").status_code == 404


def test_api41_admin_reports(client, admin):
    for path in (
        "/api/admin/revenue",
        "/api/admin/occupancy",
        "/api/admin/audit-logs",
        "/api/admin/users",
        "/api/admin/reviews",
    ):
        assert client.get(path, headers=admin["headers"]).status_code == 200, path


def test_api42_openapi_contract(client):
    spec = client.get("/openapi.json").json()
    assert spec["info"]["title"] == "QonaqHub API" and "/api/bookings" in spec["paths"]


def test_api43_method_not_allowed(client):
    assert client.delete("/api/hotels").status_code == 405


def test_api44_metrics_exposed(client):
    assert "qonaqhub_http_requests_total" in client.get("/metrics").text


# BUG-006 regression (found by OWASP ZAP API scan): ids beyond PostgreSQL INTEGER returned 500 -----
HUGE_ID = 8344676290098970843


@pytest.mark.parametrize(
    "method,path",
    [
        ("get", f"/api/hotels/{HUGE_ID}"),
        ("get", f"/api/hotels/{HUGE_ID}/availability?check_in=2027-06-01&check_out=2027-06-03"),
        ("get", f"/api/bookings/{HUGE_ID}"),
        ("post", f"/api/bookings/{HUGE_ID}/cancel"),
        ("post", f"/api/favorites/{HUGE_ID}"),
        ("get", "/api/hotels/0"),
    ],
)
def test_bug006_out_of_range_ids_are_422_not_500(client, user, method, path):
    r = getattr(client, method)(path, headers=user["headers"])
    assert r.status_code == 422, (path, r.status_code, r.text[:200])


def test_bug006_out_of_range_room_id_in_body(client, user):
    body = {"room_id": HUGE_ID, "check_in": "2027-06-01", "check_out": "2027-06-03", "guests": 1}
    assert client.post("/api/bookings", headers=user["headers"], json=body).status_code == 422
    assert client.post("/api/bookings/quote", json=body).status_code == 422
