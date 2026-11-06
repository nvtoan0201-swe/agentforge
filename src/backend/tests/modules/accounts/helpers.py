"""Scenario builders and concurrency helpers for `accounts` tests (002-accounts-tests.md)."""

import threading
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.models import BuilderProfile, RefreshToken, User
from app.modules.accounts.service import (
    ApprovalStatus,
    Role,
    UserStatus,
    generate_opaque_token,
    hash_password,
    hash_token,
)
from app.shared.auth import create_access_token
from app.shared.db import session_scope

DEFAULT_PASSWORD = "Password123"
OTHER_PASSWORD = "NewPassword456"
# Pre-computed once so scenario setup stays fast while real endpoints still run Argon2id.
DEFAULT_PASSWORD_HASH = hash_password(DEFAULT_PASSWORD)


@dataclass(frozen=True)
class SeededAliases:
    client_owner: User
    client_other: User
    builder_approved: User
    builder_pending: User
    admin: User


def create_user_row(
    db: Session,
    *,
    email: str,
    display_name: str = "Test User",
    role: Role = "CLIENT",
    status: UserStatus = "ACTIVE",
    password_hash: str = DEFAULT_PASSWORD_HASH,
    failed_login_count: int = 0,
    failed_login_window_started_at: datetime | None = None,
    locked_until: datetime | None = None,
) -> User:
    user = User(
        email=email.lower(),
        password_hash=password_hash,
        display_name=display_name,
        role=role,
        status=status,
        failed_login_count=failed_login_count,
        failed_login_window_started_at=failed_login_window_started_at,
        locked_until=locked_until,
    )
    db.add(user)
    db.flush()
    return user


def create_builder_profile_row(
    db: Session,
    *,
    user_id: UUID,
    headline: str = "AI Support Agent Specialist",
    bio: str | None = "Builds grounded no-code customer support agents.",
    skills: list[str] | None = None,
    portfolio: list[dict[str, Any]] | None = None,
    approval_status: ApprovalStatus = "APPROVED",
    rating_avg: float = 0.0,
    rating_count: int = 0,
) -> BuilderProfile:
    profile = BuilderProfile(
        user_id=user_id,
        headline=headline,
        bio=bio,
        skills=skills if skills is not None else ["RAG", "Customer Support"],
        portfolio=portfolio if portfolio is not None else [],
        approval_status=approval_status,
        rating_avg=rating_avg,
        rating_count=rating_count,
        rating_sum=round(rating_avg * rating_count),
    )
    db.add(profile)
    db.flush()
    return profile


def create_refresh_token_row(
    db: Session,
    *,
    user_id: UUID,
    raw_token: str | None = None,
    expires_at: datetime | None = None,
    revoked_at: datetime | None = None,
) -> tuple[str, RefreshToken]:
    token_value = raw_token or generate_opaque_token()
    row = RefreshToken(
        user_id=user_id,
        token_hash=hash_token(token_value),
        expires_at=expires_at or (datetime.now(UTC) + timedelta(days=7)),
        revoked_at=revoked_at,
    )
    db.add(row)
    db.flush()
    return token_value, row


def seed_aliases(db: Session) -> SeededAliases:
    """Create the five logical aliases from `002-accounts-tests.md` without fixed UUIDs."""
    client_owner = create_user_row(
        db, email="client.owner@example.com", display_name="Client Owner", role="CLIENT"
    )
    client_other = create_user_row(
        db, email="client.other@example.com", display_name="Client Other", role="CLIENT"
    )
    builder_approved = create_user_row(
        db, email="builder.approved@example.com", display_name="Builder Approved", role="BUILDER"
    )
    create_builder_profile_row(db, user_id=builder_approved.id, approval_status="APPROVED")

    builder_pending = create_user_row(
        db, email="builder.pending@example.com", display_name="Builder Pending", role="BUILDER"
    )
    create_builder_profile_row(db, user_id=builder_pending.id, approval_status="PENDING")

    admin = create_user_row(
        db, email="admin.user@example.com", display_name="Platform Admin", role="ADMIN"
    )
    return SeededAliases(
        client_owner=client_owner,
        client_other=client_other,
        builder_approved=builder_approved,
        builder_pending=builder_pending,
        admin=admin,
    )


def bearer_for(user: User) -> dict[str, str]:
    role: Role = user.role  # type: ignore[assignment]
    token = create_access_token(user.id, role).token
    return {"Authorization": f"Bearer {token}"}


def run_concurrent_sessions(
    tasks: list[Callable[[Session], Any]],
) -> list[tuple[Any | None, BaseException | None]]:
    """Run each task in its own SQLAlchemy session synchronized at a start barrier."""
    barrier = threading.Barrier(len(tasks))
    outcomes: list[tuple[Any | None, BaseException | None]] = [(None, None)] * len(tasks)

    def worker(index: int, fn: Callable[[Session], Any]) -> None:
        try:
            with session_scope() as session:
                barrier.wait(timeout=10.0)
                result = fn(session)
                outcomes[index] = (result, None)
        except BaseException as exc:
            outcomes[index] = (None, exc)

    threads = [
        threading.Thread(target=worker, args=(idx, fn), daemon=True) for idx, fn in enumerate(tasks)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=15.0)
        assert not thread.is_alive(), "Concurrent database worker timed out (possible deadlock)"
    return outcomes
