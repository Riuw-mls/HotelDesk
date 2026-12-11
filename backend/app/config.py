"""Application settings loaded from environment variables (12-factor style)."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _load_dotenv() -> None:
    """Load KEY=VALUE pairs from the project .env file without overriding real env vars."""
    env_path = Path(__file__).resolve().parents[2] / ".env"
    if not env_path.exists():
        return
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()


def _csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


@dataclass(frozen=True)
class Settings:
    """Immutable runtime settings."""

    database_url: str = field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://qonaq:qonaq_local_dev@localhost:5442/qonaqhub",
        )
    )
    jwt_secret: str = field(default_factory=lambda: os.getenv("JWT_SECRET", ""))
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = field(default_factory=lambda: int(os.getenv("JWT_EXPIRE_MINUTES", "60")))
    password_hash_iterations: int = field(default_factory=lambda: int(os.getenv("PASSWORD_HASH_ITERATIONS", "600000")))
    cors_origins: list[str] = field(
        default_factory=lambda: _csv(os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:5174"))
    )
    demo_return_verification_token: bool = field(
        default_factory=lambda: os.getenv("DEMO_RETURN_VERIFICATION_TOKEN", "true").lower() == "true"
    )
    max_login_failures: int = 5
    login_lock_seconds: int = 300
    # BUG-003: max API requests processed at the same time; must stay below the DB pool (20 + 20 overflow)
    # and the worker-thread limit (40) so that a request never waits for a connection while holding one.
    api_concurrency: int = field(default_factory=lambda: int(os.getenv("API_CONCURRENCY", "30")))
    api_queue_timeout_seconds: float = 10.0


settings = Settings()
