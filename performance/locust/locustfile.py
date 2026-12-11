"""Locust user model for QonaqHub (Practice 11).

Run headless:  locust -f performance/locust/locustfile.py --host http://127.0.0.1:8000 \
               --headless -u 50 -r 10 -t 60s --csv reports/performance/locust_50
"""

from __future__ import annotations

import random
from datetime import date, timedelta

from locust import HttpUser, between, task

CITIES = ["astana", "almaty", "shymkent", "aktau", "turkestan", "karaganda", "kokshetau", "burabay"]


class Guest(HttpUser):
    """Anonymous visitor: browses catalog and hotel pages."""

    weight = 3
    wait_time = between(1, 2)

    @task(4)
    def search(self) -> None:
        self.client.get(f"/api/hotels?city={random.choice(CITIES)}", name="/api/hotels?city=")

    @task(3)
    def hotel(self) -> None:
        self.client.get(f"/api/hotels/{random.randint(1, 32)}", name="/api/hotels/{id}")

    @task(1)
    def quote(self) -> None:
        ci = date.today() + timedelta(days=random.randint(100, 300))
        self.client.post(
            "/api/bookings/quote",
            json={
                "room_id": random.randint(1, 170),
                "check_in": str(ci),
                "check_out": str(ci + timedelta(days=2)),
                "guests": 1,
            },
            name="/api/bookings/quote",
        )


class RegisteredUser(HttpUser):
    """Signed-in user (loadtestNN accounts from seed data): login once, then reads own bookings."""

    weight = 1
    wait_time = between(1, 3)

    def on_start(self) -> None:
        n = random.randint(1, 50)
        r = self.client.post(
            "/api/auth/login",
            json={"email": f"loadtest{n:02d}@qonaqhub.kz", "password": "LoadTest2026!"},
            name="/api/auth/login",
        )
        self.headers = {"Authorization": f"Bearer {r.json().get('access_token', '')}"}

    @task(3)
    def my_bookings(self) -> None:
        self.client.get("/api/bookings", headers=self.headers, name="/api/bookings")

    @task(1)
    def me(self) -> None:
        self.client.get("/api/auth/me", headers=self.headers, name="/api/auth/me")
