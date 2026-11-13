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
from cryptography.fernet import Fernet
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
    os.environ.setdefault("AI_KEY_ENCRYPTION_KEY", Fernet.generate_key().decode())
    get_settings.cache_clear()


_configure_test_environment()

from app.main import create_app  # noqa: E402  # must be imported after the test settings
from app.modules.accounts.models import BuilderProfile, User  # noqa: E402
from app.modules.accounts.service import (  # noqa: E402
    STUB_ADMIN_ID,
    STUB_BLOCKED_CLIENT_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
    STUB_PENDING_BUILDER_ID,
    hash_password,
)
from app.shared.auth import Role, create_access_token  # noqa: E402
from app.shared.db import Base, get_engine, session_scope  # noqa: E402
from app.shared.rate_limit import rate_limiter  # noqa: E402

BACKEND_DIR = Path(__file__).resolve().parents[1]

_STUB_USER_BY_ROLE: dict[Role, UUID] = {
    "CLIENT": STUB_CLIENT_ID,
    "BUILDER": STUB_BUILDER_ID,
    "ADMIN": STUB_ADMIN_ID,
}

_TEST_PASSWORD_HASH = hash_password("TestPassword123")

_STUB_USERS: tuple[tuple[UUID, str, str, Role, str, str | None], ...] = (
    (STUB_ADMIN_ID, "stub-admin@agentforge.test", "Admin", "ADMIN", "ACTIVE", None),
    (STUB_CLIENT_ID, "stub-client1@agentforge.test", "Client One", "CLIENT", "ACTIVE", None),
    (
        STUB_BUILDER_ID,
        "stub-builder1@agentforge.test",
        "Builder One",
        "BUILDER",
        "ACTIVE",
        "APPROVED",
    ),
    (
        STUB_PENDING_BUILDER_ID,
        "stub-builder3@agentforge.test",
        "Builder Three",
        "BUILDER",
        "ACTIVE",
        "PENDING",
    ),
    (
        STUB_BLOCKED_CLIENT_ID,
        "stub-blocked@agentforge.test",
        "Blocked Client",
        "CLIENT",
        "BLOCKED",
        None,
    ),
    (
        STUB_CLIENT_OTHER_ID,
        "stub-client2@agentforge.test",
        "Client Two",
        "CLIENT",
        "ACTIVE",
        None,
    ),
)


def _ensure_stub_user(user_id: UUID) -> None:
    spec = next((item for item in _STUB_USERS if item[0] == user_id), None)
    if spec is None:
        return
    uid, email, display_name, role, status, approval_status = spec
    with session_scope() as session:
        if session.get(User, uid) is None:
            session.add(
                User(
                    id=uid,
                    email=email,
                    password_hash=_TEST_PASSWORD_HASH,
                    display_name=display_name,
                    role=role,
                    status=status,
                )
            )
            session.flush()
        if approval_status is not None and session.get(BuilderProfile, uid) is None:
            session.add(
                BuilderProfile(
                    user_id=uid,
                    headline="No-code agent builder",
                    skills=["FAQ", "Support"],
                    portfolio=[],
                    approval_status=approval_status,
                )
            )
            session.flush()


def _ensure_all_stub_users() -> None:
    for spec in _STUB_USERS:
        _ensure_stub_user(spec[0])


def _needs_legacy_stub_users(node_path: Path) -> bool:
    parts = node_path.parts
    if parts[-2:] == ("shared", "test_auth.py"):
        return True
    if "modules" in parts:
        idx = parts.index("modules")
        if idx + 1 < len(parts) and parts[idx + 1] != "accounts":
            return True
    return False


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


# Any fixed number; PostgreSQL advisory locks are scoped to one database.
_TEST_RUN_LOCK_KEY = 300_13002


@pytest.fixture(scope="session")
def migrated_database() -> Iterator[None]:
    """Create the test database if needed and run every migration (`alembic upgrade head`).

    The run holds an advisory lock on the database until it ends: two runs on one database
    truncate each other's rows between tests, which made tests fail at random.
    """
    _create_test_database_if_missing(get_settings().database_url)
    with get_engine().connect() as lock_connection:
        locked = lock_connection.execute(
            text("SELECT pg_try_advisory_lock(:key)"), {"key": _TEST_RUN_LOCK_KEY}
        ).scalar()
        lock_connection.commit()  # the session-level lock outlives the transaction
        if not locked:
            pytest.exit(
                "Another test run is using TEST_DATABASE_URL. Wait for it to finish, or point "
                "this run at another database.",
                returncode=3,
            )
        command.upgrade(Config(str(BACKEND_DIR / "alembic.ini")), "head")
        yield


def _empty_all_tables() -> None:
    tables = ", ".join(f'"{table.name}"' for table in Base.metadata.sorted_tables)
    if tables:
        with get_engine().begin() as connection:
            connection.execute(text(f"TRUNCATE {tables} RESTART IDENTITY CASCADE"))


@pytest.fixture(autouse=True)
def _reset_rate_limits() -> None:
    rate_limiter.reset()


@pytest.fixture(autouse=True)
def _provide_stub_users_for_other_modules(
    request: pytest.FixtureRequest,
) -> Iterator[None]:
    """Provide the fixed stub accounts for shared auth tests and non-accounts module tests."""
    if not _needs_legacy_stub_users(Path(str(request.path))):
        yield
        return
    request.getfixturevalue("migrated_database")
    _ensure_all_stub_users()
    yield
    _empty_all_tables()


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
def auth_headers(migrated_database: None) -> Callable[..., dict[str, str]]:
    """`auth_headers(role="CLIENT")` creates a real user row and returns a Bearer header."""

    def build(role: Role = "CLIENT") -> dict[str, str]:
        user_id = _STUB_USER_BY_ROLE[role]
        _ensure_stub_user(user_id)
        token = create_access_token(user_id, role).token
        return {"Authorization": f"Bearer {token}"}

    return build
