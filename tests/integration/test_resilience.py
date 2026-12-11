"""BUG-003 regression tests: the API must degrade with 503, never hang, and never leak DB connections."""

import asyncio
import dataclasses

import pytest
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app import main
from app.db import engine, get_db

pytestmark = [pytest.mark.integration, pytest.mark.regression, pytest.mark.p1]


def test_connections_are_returned_to_the_pool(client, user):
    for i in range(60):
        client.get("/api/hotels", params={"page": 1 + i % 3})
        client.get("/api/bookings", headers=user["headers"])
    assert engine.pool.checkedout() == 0


def test_pool_exhaustion_is_reported_as_503(client):
    async def exhausted():
        raise PoolTimeoutError("QueuePool limit reached")
        yield  # pragma: no cover

    main.app.dependency_overrides[get_db] = exhausted
    try:
        r = client.get("/api/cities")
    finally:
        main.app.dependency_overrides.clear()
    assert r.status_code == 503
    assert r.headers["Retry-After"] == "2"


def test_admission_control_rejects_when_all_slots_busy(client, monkeypatch):
    monkeypatch.setattr(main, "API_SLOTS", asyncio.Semaphore(0))
    monkeypatch.setattr(main, "settings", dataclasses.replace(main.settings, api_queue_timeout_seconds=0.05))
    assert client.get("/api/health").status_code == 503
    assert client.get("/").status_code == 200  # non-API paths are not limited


def test_concurrency_limit_is_below_pool_size():
    assert main.settings.api_concurrency < engine.pool.size() + engine.pool._max_overflow
