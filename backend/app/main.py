"""QonaqHub FastAPI application entry point."""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from sqlalchemy.exc import DataError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app import __version__
from app.config import settings
from app.routers import admin, auth, bookings, catalog, me

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
logger = logging.getLogger("qonaqhub")

REQUESTS = Counter("qonaqhub_http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram(
    "qonaqhub_http_request_duration_seconds",
    "HTTP request latency",
    ["method", "route"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1, 2.5, 5, 10),
)

app = FastAPI(
    title="QonaqHub API",
    version=__version__,
    description=(
        "REST API of **QonaqHub** — hotel search & booking platform for Kazakhstan.\n\n"
        "Exam project of Mels Fariza (АЖ-43). All hotels, prices and ratings are demo data. "
        "Payments are simulated in test mode."
    ),
    openapi_tags=[
        {"name": "auth", "description": "Registration, verification, JWT login"},
        {"name": "catalog", "description": "Cities, hotels, availability, offers"},
        {"name": "bookings", "description": "Booking lifecycle"},
        {"name": "profile", "description": "Favorites, reviews, profile"},
        {"name": "admin", "description": "Administration (admin role)"},
    ],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "geolocation=(), camera=(), microphone=()",
    "Cross-Origin-Resource-Policy": "same-site",
}
API_CSP = "default-src 'none'; frame-ancestors 'none'"
DOCS_CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https://fastapi.tiangolo.com; "
    "frame-ancestors 'none'"
)


API_SLOTS = asyncio.Semaphore(settings.api_concurrency)


async def _limited(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """BUG-003: admission control. Excess API requests wait here, on the event loop, holding neither a worker
    thread nor a DB connection; after ``api_queue_timeout_seconds`` they get 503 instead of hanging."""
    if not request.url.path.startswith("/api/"):
        return await call_next(request)
    try:
        await asyncio.wait_for(API_SLOTS.acquire(), settings.api_queue_timeout_seconds)
    except TimeoutError:
        return JSONResponse(
            {"detail": "Service is temporarily overloaded, retry later"}, status_code=503, headers={"Retry-After": "2"}
        )
    try:
        return await call_next(request)
    finally:
        API_SLOTS.release()


@app.middleware("http")
async def observe(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    start = time.perf_counter()
    try:
        response = await _limited(request, call_next)
    except Exception:  # pylint: disable=broad-exception-caught  # last-resort guard: never leak stack traces to the client
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        response = JSONResponse({"detail": "Internal server error"}, status_code=500)
    elapsed = time.perf_counter() - start
    route = request.scope.get("route")
    route_path = getattr(route, "path", "unmatched")
    REQUESTS.labels(request.method, route_path, str(response.status_code)).inc()
    LATENCY.labels(request.method, route_path).observe(elapsed)
    for key, value in SECURITY_HEADERS.items():
        response.headers.setdefault(key, value)
    is_docs = request.url.path in ("/docs", "/redoc", "/docs/oauth2-redirect")
    response.headers.setdefault("Content-Security-Policy", DOCS_CSP if is_docs else API_CSP)
    if request.url.path.startswith("/api/auth") or request.url.path.startswith("/api/bookings"):
        response.headers["Cache-Control"] = "no-store"
    response.headers["X-Response-Time-ms"] = f"{elapsed * 1000:.1f}"
    return response


@app.exception_handler(DataError)
async def invalid_db_value(request: Request, _exc: DataError) -> JSONResponse:
    """BUG-006 safety net: a value the database cannot store is a client error (422), not a crash (500)."""
    logger.warning("Rejected value out of database range on %s %s", request.method, request.url.path)
    return JSONResponse({"detail": "Value out of allowed range"}, status_code=422)


@app.exception_handler(PoolTimeoutError)
async def pool_exhausted(request: Request, _exc: PoolTimeoutError) -> JSONResponse:
    """BUG-003: an exhausted connection pool is an overload, not a crash → 503 + Retry-After."""
    logger.warning("DB pool exhausted on %s %s", request.method, request.url.path)
    return JSONResponse(
        {"detail": "Service is temporarily overloaded, retry later"}, status_code=503, headers={"Retry-After": "2"}
    )


app.include_router(catalog.router)
app.include_router(auth.router)
app.include_router(bookings.router)
app.include_router(me.router)
app.include_router(admin.router)


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/", include_in_schema=False)
def root() -> dict[str, str]:
    return {"service": "QonaqHub API", "version": __version__, "docs": "/docs"}
