"""Alembic environment: uses DATABASE_URL from the app settings (or ALEMBIC_URL)."""

from __future__ import annotations

import os

from alembic import context
from sqlalchemy import create_engine

from app import models  # noqa: F401  # registers all tables on Base.metadata
from app.config import settings
from app.db import Base

target_metadata = Base.metadata
URL = os.getenv("ALEMBIC_URL", settings.database_url)


def run_migrations_offline() -> None:
    context.configure(url=URL, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = create_engine(URL)
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
