"""Database engine, session factory and declarative base."""

from __future__ import annotations

from collections.abc import AsyncIterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=20,
    max_overflow=20,
    # BUG-003: fail fast (503) instead of letting requests queue for 30 s when the pool is exhausted
    pool_timeout=5,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


async def get_db() -> AsyncIterator[Session]:
    """FastAPI dependency that yields a session and always closes it.

    BUG-003 fix: the dependency is an *async* generator, so creating and closing the session happens on the
    event loop. A sync generator needs a worker thread for both steps; under 100+ concurrent users all 40
    worker threads were blocked waiting for a pool connection while the connections were held by requests
    waiting for a worker thread (deadlock until pool_timeout). The async version also guarantees that
    ``close()`` runs when the client disconnects and the request task is cancelled.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
