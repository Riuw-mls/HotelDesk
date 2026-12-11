#!/usr/bin/env python3
"""Generate the QonaqHub Postman collections + environment (Practice 9, 15).

Files produced in postman/:
  QonaqHub_API.postman_collection.json              45 API scenarios (GET/POST/PUT/PATCH/DELETE)
  QonaqHub_Integration_Chain.postman_collection.json Practice 15 chain with automatic token/id passing
  QonaqHub_L9_Failure_Analysis.postman_collection.json Lecture 9 task 4: wrong URL / wrong expectation
  QonaqHub_Local.postman_environment.json
"""

from __future__ import annotations

import json
import uuid
from pathlib import Path

HERE = Path(__file__).parent


def req(
    name: str,
    method: str,
    path: str,
    tests: list[str],
    body: dict | None = None,
    auth: str | None = None,
    prerequest: list[str] | None = None,
    query: str = "",
) -> dict:
    headers = [{"key": "Content-Type", "value": "application/json"}] if body is not None else []
    if auth:
        headers.append({"key": "Authorization", "value": f"Bearer {{{{{auth}}}}}"})
    url = "{{baseUrl}}" + path + (("?" + query) if query else "")
    item: dict = {
        "name": name,
        "request": {"method": method, "header": headers, "url": url},
        "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": tests}}],
    }
    if body is not None:
        item["request"]["body"] = {"mode": "raw", "raw": json.dumps(body, ensure_ascii=False, indent=2)}
    if prerequest:
        item["event"].append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest}})
    return item


def status(code: int) -> str:
    return f'pm.test("Status {code}", () => pm.response.to.have.status({code}));'


TIME = 'pm.test("Response time < 800 ms", () => pm.expect(pm.response.responseTime).to.be.below(800));'
JSON = 'pm.test("Content-Type is JSON", () => pm.response.to.have.header("Content-Type", "application/json"));'
SEC = 'pm.test("Security headers", () => { pm.response.to.have.header("X-Content-Type-Options", "nosniff"); pm.response.to.have.header("X-Frame-Options", "DENY"); });'
DATES = [
    "const d = (n) => { const x = new Date(); x.setDate(x.getDate() + n); return x.toISOString().slice(0, 10); };",
    "const off = 150 + Math.floor(Math.random() * 180);",
    "pm.collectionVariables.set('checkIn', d(off)); pm.collectionVariables.set('checkOut', d(off + 2));",
    "pm.collectionVariables.set('checkOut2', d(off + 4)); pm.collectionVariables.set('checkOut31', d(off + 31));",
    "pm.collectionVariables.set('roomId', String(1 + Math.floor(Math.random() * 170)));",
]
HOTEL_SCHEMA = {
    "type": "object",
    "required": ["items", "total", "page", "page_size"],
    "properties": {
        "items": {"type": "array", "items": {"type": "object", "required": ["id", "name", "stars", "rating", "city"]}},
        "total": {"type": "integer"},
    },
}
BOOKING_SCHEMA = {
    "type": "object",
    "required": ["id", "reference", "status", "nights", "total_amount"],
    "properties": {
        "status": {"enum": ["pending", "confirmed", "checked_in", "completed", "cancelled"]},
        "nights": {"type": "integer", "minimum": 1, "maximum": 30},
    },
}


def schema(s: dict, name: str = "JSON Schema valid") -> str:
    return f'pm.test("{name}", () => pm.response.to.have.jsonSchema({json.dumps(s)}));'


def api_collection() -> dict:
    login_user = [
        status(200),
        TIME,
        'pm.collectionVariables.set("userToken", pm.response.json().access_token);',
        'pm.test("Token type bearer", () => pm.expect(pm.response.json().token_type).to.eql("bearer"));',
    ]
    login_admin = [status(200), 'pm.collectionVariables.set("adminToken", pm.response.json().access_token);']
    folders = {
        "01 Auth": [
            req(
                "API-01 Login demo user",
                "POST",
                "/api/auth/login",
                login_user,
                {"email": "{{userEmail}}", "password": "{{userPassword}}"},
            ),
            req(
                "API-02 Login admin",
                "POST",
                "/api/auth/login",
                login_admin,
                {"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
            ),
            req(
                "API-03 Login wrong password → 401",
                "POST",
                "/api/auth/login",
                [status(401)],
                {"email": "{{userEmail}}", "password": "Wrong12345"},
            ),
            req(
                "API-04 Register invalid email → 422",
                "POST",
                "/api/auth/register",
                [status(422)],
                {"email": "bad", "password": "Qonaq2026", "full_name": "X Y"},
            ),
            req(
                "API-05 Register weak password → 422",
                "POST",
                "/api/auth/register",
                [
                    status(422),
                    'pm.test("Mentions password", () => pm.expect(pm.response.text()).to.include("password"));',
                ],
                {"email": "weak@test.kz", "password": "123", "full_name": "X Y"},
            ),
            req(
                "API-06 Register new user → 201",
                "POST",
                "/api/auth/register",
                [
                    status(201),
                    'pm.test("No password in body", () => pm.expect(pm.response.json().user).to.not.have.property("password_hash"));',
                ],
                {
                    "email": "pm.{{$timestamp}}.{{$randomInt}}@test.qonaqhub.kz",
                    "password": "Qonaq2026",
                    "full_name": "Postman User",
                },
            ),
            req(
                "API-07 Me with token",
                "GET",
                "/api/auth/me",
                [status(200), JSON, 'pm.test("Role user", () => pm.expect(pm.response.json().role).to.eql("user"));'],
                auth="userToken",
            ),
            req(
                "API-08 Me without token → 401",
                "GET",
                "/api/auth/me",
                [status(401), 'pm.test("WWW-Authenticate", () => pm.response.to.have.header("WWW-Authenticate"));'],
            ),
            req(
                "API-09 PATCH profile",
                "PATCH",
                "/api/users/me",
                [status(200)],
                {"phone": "+7 701 000 00 01"},
                auth="userToken",
            ),
        ],
        "02 Catalog (GET)": [
            req("API-10 Health", "GET", "/api/health", [status(200), TIME, SEC]),
            req(
                "API-11 Cities = 8",
                "GET",
                "/api/cities",
                [status(200), 'pm.test("8 cities", () => pm.expect(pm.response.json()).to.have.length(8));'],
            ),
            req("API-12 Hotels schema", "GET", "/api/hotels", [status(200), JSON, TIME, schema(HOTEL_SCHEMA)]),
            req(
                "API-13 Filter city=almaty",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'pm.test("All Almaty", () => pm.response.json().items.forEach(h => pm.expect(h.city.slug).to.eql("almaty")));',
                ],
                query="city=almaty",
            ),
            req(
                "API-14 Filter price 20000–30000",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'pm.test("In range", () => pm.response.json().items.forEach(h => pm.expect(Number(h.min_price)).to.be.within(20000, 30000)));',
                ],
                query="min_price=20000&max_price=30000&page_size=50",
            ),
            req(
                "API-15 Filter stars 5",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'pm.test("5 stars", () => pm.response.json().items.forEach(h => pm.expect(h.stars).to.eql(5)));',
                ],
                query="stars=5&page_size=50",
            ),
            req(
                "API-16 Filter pool+wifi",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'pm.test("Has pool", () => pm.response.json().items.forEach(h => pm.expect(h.amenities.map(a => a.code)).to.include("pool")));',
                ],
                query="pool=true&wifi=true&page_size=50",
            ),
            req(
                "API-17 Sort price asc",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'const p = pm.response.json().items.map(h => Number(h.min_price)); pm.test("Sorted", () => pm.expect(p).to.eql([...p].sort((a,b)=>a-b)));',
                ],
                query="sort=price_asc&page_size=50",
            ),
            req(
                "API-18 Sort rating",
                "GET",
                "/api/hotels",
                [
                    status(200),
                    'const p = pm.response.json().items.map(h => Number(h.rating)); pm.test("Sorted desc", () => pm.expect(p).to.eql([...p].sort((a,b)=>b-a)));',
                ],
                query="sort=rating&page_size=50",
            ),
            req("API-19 Invalid sort → 422", "GET", "/api/hotels", [status(422)], query="sort=random"),
            req("API-20 Page size 1000 → 422", "GET", "/api/hotels", [status(422)], query="page_size=1000"),
            req(
                "API-21 Hotel detail",
                "GET",
                "/api/hotels/1",
                [status(200), 'pm.test("Has rooms", () => pm.expect(pm.response.json().rooms.length).to.be.above(0));'],
            ),
            req("API-22 Hotel 404", "GET", "/api/hotels/99999", [status(404)]),
            req("API-23 Hotel id wrong type → 422", "GET", "/api/hotels/abc", [status(422)]),
            req(
                "API-24 Offers",
                "GET",
                "/api/offers",
                [
                    status(200),
                    'pm.test("QONAQ10 present", () => pm.expect(pm.response.json().map(o => o.code)).to.include("QONAQ10"));',
                ],
            ),
            req("API-25 Featured", "GET", "/api/hotels/featured", [status(200)]),
            req(
                "API-26 SQL injection in q",
                "GET",
                "/api/hotels",
                [status(200), 'pm.test("No data leak", () => pm.expect(pm.response.json().total).to.eql(0));'],
                query="q=' OR 1=1 --",
            ),
        ],
        "03 Bookings (POST/PUT/DELETE)": [
            req(
                "API-27 Quote",
                "POST",
                "/api/bookings/quote",
                [status(200), 'pm.test("nights=2", () => pm.expect(pm.response.json().nights).to.eql(2));'],
                {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut}}", "guests": 1},
                prerequest=DATES,
            ),
            req(
                "API-28 Quote with promo",
                "POST",
                "/api/bookings/quote",
                [status(200), 'pm.test("10%", () => pm.expect(pm.response.json().promo_percent).to.eql(10));'],
                {
                    "room_id": "{{roomId}}",
                    "check_in": "{{checkIn}}",
                    "check_out": "{{checkOut}}",
                    "guests": 1,
                    "promo_code": "QONAQ10",
                },
            ),
            req(
                "API-29 Quote 31 nights → 422",
                "POST",
                "/api/bookings/quote",
                [
                    status(422),
                    'pm.test("STAY_TOO_LONG", () => pm.expect(pm.response.json().detail.code).to.eql("STAY_TOO_LONG"));',
                ],
                {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut31}}", "guests": 1},
            ),
            req(
                "API-30 Create booking without token → 401",
                "POST",
                "/api/bookings",
                [status(401)],
                {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut}}", "guests": 1},
            ),
            req(
                "API-31 Create booking",
                "POST",
                "/api/bookings",
                [
                    status(201),
                    schema(BOOKING_SCHEMA),
                    'pm.collectionVariables.set("bookingId", pm.response.json().id);',
                    'pm.test("Cache-Control no-store", () => pm.response.to.have.header("Cache-Control", "no-store"));',
                ],
                {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut}}", "guests": 1},
                auth="userToken",
            ),
            req(
                "API-32 Same room again → 409",
                "POST",
                "/api/bookings",
                [status(409)],
                {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut}}", "guests": 1},
                auth="userToken",
            ),
            req(
                "API-33 Get booking",
                "GET",
                "/api/bookings/{{bookingId}}",
                [status(200), 'pm.test("Pending", () => pm.expect(pm.response.json().status).to.eql("pending"));'],
                auth="userToken",
            ),
            req(
                "API-34 PUT change dates",
                "PUT",
                "/api/bookings/{{bookingId}}",
                [status(200), 'pm.test("4 nights", () => pm.expect(pm.response.json().nights).to.eql(4));'],
                {"check_in": "{{checkIn}}", "check_out": "{{checkOut2}}", "guests": 1},
                auth="userToken",
            ),
            req(
                "API-35 Pay (test mode)",
                "POST",
                "/api/bookings/{{bookingId}}/pay",
                [status(200), 'pm.test("succeeded", () => pm.expect(pm.response.json().status).to.eql("succeeded"));'],
                {"scenario": "success"},
                auth="userToken",
            ),
            req(
                "API-36 Pay twice → 409",
                "POST",
                "/api/bookings/{{bookingId}}/pay",
                [status(409)],
                {"scenario": "success"},
                auth="userToken",
            ),
            req(
                "API-37 PDF confirmation",
                "GET",
                "/api/bookings/{{bookingId}}/confirmation.pdf",
                [status(200), 'pm.test("PDF", () => pm.response.to.have.header("Content-Type", "application/pdf"));'],
                auth="userToken",
            ),
            req("API-38 Favorites add", "POST", "/api/favorites/2", [status(201)], auth="userToken"),
            req("API-39 Favorites delete", "DELETE", "/api/favorites/2", [status(204)], auth="userToken"),
            req(
                "API-40 Cancel booking",
                "POST",
                "/api/bookings/{{bookingId}}/cancel",
                [status(200), 'pm.test("cancelled", () => pm.expect(pm.response.json().status).to.eql("cancelled"));'],
                auth="userToken",
            ),
        ],
        "04 Admin & RBAC": [
            req("API-41 User → admin stats 403", "GET", "/api/admin/stats", [status(403)], auth="userToken"),
            req(
                "API-42 Admin stats",
                "GET",
                "/api/admin/stats",
                [status(200), 'pm.test("30+ hotels", () => pm.expect(pm.response.json().hotels).to.be.at.least(30));'],
                auth="adminToken",
            ),
            req(
                "API-43 Admin PATCH booking status (cancelled → confirmed) 409",
                "PATCH",
                "/api/admin/bookings/{{bookingId}}/status",
                [status(409)],
                {"status": "confirmed"},
                auth="adminToken",
            ),
            req(
                "API-44 Admin create hotel",
                "POST",
                "/api/admin/hotels",
                [status(201), 'pm.collectionVariables.set("newHotelId", pm.response.json().id);'],
                {
                    "city_id": 1,
                    "name": "Postman Hotel {{$timestamp}}",
                    "stars": 3,
                    "address": "Test st. 1",
                    "amenity_codes": ["wifi"],
                },
                auth="adminToken",
            ),
            req(
                "API-45 Admin PATCH hotel",
                "PATCH",
                "/api/admin/hotels/{{newHotelId}}",
                [status(200), 'pm.test("stars=4", () => pm.expect(pm.response.json().stars).to.eql(4));'],
                {"stars": 4},
                auth="adminToken",
            ),
            req(
                "API-46 Admin DELETE hotel",
                "DELETE",
                "/api/admin/hotels/{{newHotelId}}",
                [status(204)],
                auth="adminToken",
            ),
            req(
                "API-47 Audit log",
                "GET",
                "/api/admin/audit-logs",
                [status(200), 'pm.test("Has entries", () => pm.expect(pm.response.json().length).to.be.above(0));'],
                auth="adminToken",
            ),
        ],
    }
    return {
        "info": {
            "_postman_id": str(uuid.uuid5(uuid.NAMESPACE_URL, "qonaqhub-api")),
            "name": "QonaqHub API — Practice 9 (47 scenarios)",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [{"name": k, "item": v} for k, v in folders.items()],
        "variable": [
            {"key": k, "value": ""}
            for k in (
                "userToken",
                "adminToken",
                "bookingId",
                "roomId",
                "checkIn",
                "checkOut",
                "checkOut2",
                "checkOut31",
                "newHotelId",
            )
        ],
    }


def chain_collection() -> dict:
    items = [
        req(
            "1. Register",
            "POST",
            "/api/auth/register",
            [
                status(201),
                "const b = pm.response.json();",
                'pm.collectionVariables.set("verifyToken", b.verification_token);',
                'pm.collectionVariables.set("userId", b.user.id);',
                'pm.test("verification token issued", () => pm.expect(b.verification_token).to.be.a("string"));',
            ],
            {"email": "{{chainEmail}}", "password": "Qonaq2026", "full_name": "Chain User"},
            prerequest=['pm.collectionVariables.set("chainEmail", `chain.${Date.now()}@test.qonaqhub.kz`);', *DATES],
        ),
        req(
            "2. Verify e-mail",
            "POST",
            "/api/auth/verify-email",
            [status(200), 'pm.test("verified", () => pm.expect(pm.response.json().email_verified).to.be.true);'],
            {"token": "{{verifyToken}}"},
        ),
        req(
            "3. Login → token",
            "POST",
            "/api/auth/login",
            [
                status(200),
                'pm.collectionVariables.set("token", pm.response.json().access_token);',
                'pm.test("JWT has 3 parts", () => pm.expect(pm.response.json().access_token.split(".")).to.have.length(3));',
            ],
            {"email": "{{chainEmail}}", "password": "Qonaq2026"},
        ),
        req(
            "4. Search hotel (Burabay, available)",
            "GET",
            "/api/hotels",
            [
                status(200),
                "const h = pm.response.json().items[0];",
                'pm.collectionVariables.set("hotelId", h.id);',
                'pm.test("found", () => pm.expect(h).to.be.an("object"));',
            ],
            query="city=burabay&check_in={{checkIn}}&check_out={{checkOut}}&guests=2&available_only=true",
        ),
        req(
            "5. Availability → roomId",
            "GET",
            "/api/hotels/{{hotelId}}/availability",
            [
                status(200),
                "const r = pm.response.json().find(x => x.available && x.capacity >= 2);",
                'pm.collectionVariables.set("roomId", r.id);',
                'pm.collectionVariables.set("pricePerNight", r.price_per_night);',
            ],
            query="check_in={{checkIn}}&check_out={{checkOut}}&guests=2",
        ),
        req(
            "6. Create booking",
            "POST",
            "/api/bookings",
            [
                status(201),
                "const b = pm.response.json();",
                'pm.collectionVariables.set("bookingId", b.id);',
                'pm.collectionVariables.set("reference", b.reference);',
                'pm.test("total = price × nights", () => pm.expect(Number(b.total_amount)).to.eql(Number(pm.collectionVariables.get("pricePerNight")) * 2));',
                'pm.test("owner = registered user", () => pm.expect(b.user_id).to.eql(Number(pm.collectionVariables.get("userId"))));',
            ],
            {"room_id": "{{roomId}}", "check_in": "{{checkIn}}", "check_out": "{{checkOut}}", "guests": 2},
            auth="token",
        ),
        req(
            "7. Get booking",
            "GET",
            "/api/bookings/{{bookingId}}",
            [
                status(200),
                'pm.test("same reference", () => pm.expect(pm.response.json().reference).to.eql(pm.collectionVariables.get("reference")));',
            ],
            auth="token",
        ),
        req(
            "8. Modify booking (PUT)",
            "PUT",
            "/api/bookings/{{bookingId}}",
            [
                status(200),
                'pm.test("4 nights", () => pm.expect(pm.response.json().nights).to.eql(4));',
                'pm.test("recalculated", () => pm.expect(Number(pm.response.json().total_amount)).to.eql(Number(pm.collectionVariables.get("pricePerNight")) * 4));',
            ],
            {"check_in": "{{checkIn}}", "check_out": "{{checkOut2}}", "guests": 2},
            auth="token",
        ),
        req(
            "9. Cancel booking",
            "POST",
            "/api/bookings/{{bookingId}}/cancel",
            [status(200), 'pm.test("cancelled", () => pm.expect(pm.response.json().status).to.eql("cancelled"));'],
            auth="token",
        ),
        req(
            "10. Verify history contains cancelled booking",
            "GET",
            "/api/bookings",
            [
                status(200),
                'pm.test("in history", () => pm.expect(pm.response.json().find(b => b.id == pm.collectionVariables.get("bookingId")).status).to.eql("cancelled"));',
            ],
            auth="token",
            query="scope=history",
        ),
    ]
    return {
        "info": {
            "name": "QonaqHub Integration Chain — Practice 15 (Lecture 9)",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": items,
        "variable": [
            {"key": k, "value": ""}
            for k in (
                "chainEmail",
                "verifyToken",
                "userId",
                "token",
                "hotelId",
                "roomId",
                "pricePerNight",
                "bookingId",
                "reference",
                "checkIn",
                "checkOut",
                "checkOut2",
                "checkOut31",
            )
        ],
    }


def failure_collection() -> dict:
    """Lecture 9, task 4: tests that are EXPECTED to fail, to analyse the reasons."""
    return {
        "info": {
            "name": "QonaqHub L9 — Failure analysis (expected to FAIL)",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "item": [
            req("F-1 Wrong URL /api/hotel (typo)", "GET", "/api/hotel", [status(200)]),
            req(
                "F-2 Wrong expectation: 9 cities",
                "GET",
                "/api/cities",
                [
                    status(200),
                    'pm.test("9 cities (wrong expectation)", () => pm.expect(pm.response.json()).to.have.length(9));',
                ],
            ),
            req(
                "F-3 Wrong type: rating as number",
                "GET",
                "/api/hotels/1",
                [
                    status(200),
                    'pm.test("rating is number (wrong, API returns string decimal)", () => pm.expect(pm.response.json().rating).to.be.a("number"));',
                ],
            ),
        ],
    }


def environment() -> dict:
    vals = {
        "baseUrl": "http://127.0.0.1:8000",
        "userEmail": "aigerim@qonaqhub.kz",
        "userPassword": "QonaqUser2026!",
        "adminEmail": "admin@qonaqhub.kz",
        "adminPassword": "QonaqAdmin2026!",
    }
    return {
        "id": str(uuid.uuid5(uuid.NAMESPACE_URL, "qonaqhub-env")),
        "name": "QonaqHub Local",
        "values": [
            {"key": k, "value": v, "type": "secret" if "Password" in k else "default", "enabled": True}
            for k, v in vals.items()
        ],
        "_postman_variable_scope": "environment",
    }


def main() -> None:
    (HERE / "QonaqHub_API.postman_collection.json").write_text(
        json.dumps(api_collection(), indent=2, ensure_ascii=False)
    )
    (HERE / "QonaqHub_Integration_Chain.postman_collection.json").write_text(
        json.dumps(chain_collection(), indent=2, ensure_ascii=False)
    )
    (HERE / "QonaqHub_L9_Failure_Analysis.postman_collection.json").write_text(
        json.dumps(failure_collection(), indent=2, ensure_ascii=False)
    )
    (HERE / "QonaqHub_Local.postman_environment.json").write_text(json.dumps(environment(), indent=2))
    print("collections written")


if __name__ == "__main__":
    main()
