"""Shared test fixtures: test database, API client and `auth_headers()`.

Tests always use the database in TEST_DATABASE_URL (created and migrated on first use, emptied
between tests) and always run with AI_MODE=fake (conventions.md, Section 4).
"""

import os
import tempfile
from collections.abc import Callable, Iterator
from pathlib import Path
from uuid import UUID

import pytest
from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.shared.config import Settings, get_settings


def _configure_test_environment() -> None:
    """Point the application at the test database before anything reads the settings."""
    test_database_url = Settings(
        app_env="test",
        database_url="unused",
        frontend_url="http://localhost:5173",
        public_app_url="http://localhost:5173",
        jwt_secret="unused",
        ai_mode="fake",
        storage_dir="unused",
    ).test_database_url
    if not test_database_url:
        raise pytest.UsageError("Set TEST_DATABASE_URL in src/backend/.env to run the tests.")
    os.environ.update(
        {
            "APP_ENV": "test",
            "AI_MODE": "fake",
            "DATABASE_URL": test_database_url,
            "STORAGE_DIR": tempfile.mkdtemp(prefix="agentforge-test-storage-"),
        }
    )
    os.environ.setdefault("JWT_SECRET", "test-only-secret-with-at-least-32-bytes!")
    os.environ.setdefault("FRONTEND_URL", "http://localhost:5173")
    os.environ.setdefault("PUBLIC_APP_URL", "http://localhost:5173")
    get_settings.cache_clear()


_configure_test_environment()

from app.main import create_app  # noqa: E402  # must be imported after the test settings
from app.modules.accounts.service import (  # noqa: E402
    STUB_ADMIN_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
)
from app.shared.auth import Role, create_access_token  # noqa: E402
from app.shared.db import Base, get_engine, session_scope  # noqa: E402
from app.shared.rate_limit import rate_limiter  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]

# TODO(feature 002): create real users in `auth_headers` once `accounts` replaces its stub.
_STUB_USER_BY_ROLE: dict[Role, UUID] = {
    "CLIENT": STUB_CLIENT_ID,
    "BUILDER": STUB_BUILDER_ID,
    "ADMIN": STUB_ADMIN_ID,
}


def _create_test_database_if_missing(database_url: str) -> None:
    url = make_url(database_url)
    server_engine = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with server_engine.connect() as connection:
            exists = connection.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": url.database}
            ).scalar()
            if not exists:
                connection.execute(text(f'CREATE DATABASE "{url.database}"'))
    finally:
        server_engine.dispose()


@pytest.fixture(scope="session")
def migrated_database() -> None:
    """Create the test database if needed and run every migration (`alembic upgrade head`)."""
    _create_test_database_if_missing(get_settings().database_url)
    command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")


def _empty_all_tables() -> None:
    tables = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
    if tables:
        with get_engine().begin() as connection:
            connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture(autouse=True)
def _reset_rate_limits() -> None:
    rate_limiter.reset()


@pytest.fixture
def db(migrated_database: None) -> Iterator[Session]:
    with session_scope() as session:
        yield session
    _empty_all_tables()


@pytest.fixture
def api_app() -> FastAPI:
    return create_app()


@pytest.fixture
def client(migrated_database: None, api_app: FastAPI) -> Iterator[TestClient]:
    with TestClient(api_app) as test_client:
        yield test_client
    _empty_all_tables()


@pytest.fixture
def auth_headers() -> Callable[..., dict[str, str]]:
    """`auth_headers(role="CLIENT")` returns a valid Authorization header for a user of `role`."""

    def build(role: Role = "CLIENT") -> dict[str, str]:
        user_id = _STUB_USER_BY_ROLE[role]
        token = create_access_token(user_id, role).token
        return {"Authorization": f"Bearer {token}"}

    return build
