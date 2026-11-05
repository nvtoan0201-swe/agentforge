"""Multi-session PostgreSQL concurrency tests for `accounts` (TC-002-023..025, 027, 028)."""

from datetime import UTC, datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.accounts.models import BuilderProfile, PasswordResetToken, RefreshToken, User
from app.modules.accounts.schemas import (
    BuilderProfileInput,
    ForgotPasswordInput,
    LoginInput,
    PortfolioItemSchema,
    ResetPasswordInput,
)
from app.modules.accounts.service import (
    AuthService,
    BuilderService,
    generate_opaque_token,
    hash_token,
)
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.accounts.helpers import (
    OTHER_PASSWORD,
    create_builder_profile_row,
    create_refresh_token_row,
    create_user_row,
    run_concurrent_sessions,
)


def test_tc_002_023_concurrent_wrong_passwords_serialize_on_user_lock() -> None:
    """TC-002-023: Four failures + five concurrent wrong-password calls lock cleanly once."""
    now = datetime.now(UTC)
    with session_scope() as session:
        user = create_user_row(
            session,
            email="concurrent.lock@example.com",
            failed_login_count=4,
            failed_login_window_started_at=now - timedelta(minutes=1),
        )
        user_id = user.id

    def wrong_login(db: Session) -> None:
        AuthService().login(
            db,
            LoginInput(email="concurrent.lock@example.com", password="WrongPassword1"),
        )

    outcomes = run_concurrent_sessions([wrong_login for _ in range(5)])
    errors = [err for _, err in outcomes]
    assert len(errors) == 5
    assert all(
        isinstance(err, AppError) and err.code == "AUTH_INVALID_CREDENTIALS" for err in errors
    )

    with session_scope() as session:
        reloaded = session.get(User, user_id)
        assert reloaded is not None
        # Exactly the 5th attempt hits the threshold and sets locked_until; the remaining 4 see the
        # active lock and return AUTH_INVALID_CREDENTIALS without incrementing or extending it.
        assert reloaded.failed_login_count == 5
        assert reloaded.locked_until is not None


def test_tc_002_024_concurrent_refresh_with_same_token_rotates_once_and_revokes_on_reuse() -> None:
    """TC-002-024: Concurrent refresh with same token rotates once; second triggers revocation."""
    with session_scope() as session:
        user = create_user_row(session, email="concurrent.refresh@example.com")
        raw_token, _ = create_refresh_token_row(session, user_id=user.id)
        user_id = user.id

    def do_refresh(db: Session) -> str:
        issued = AuthService().refresh(db, raw_token)
        return issued.refresh_token

    outcomes = run_concurrent_sessions([do_refresh, do_refresh])
    successes = [res for res, err in outcomes if err is None and res is not None]
    failures = [err for _, err in outcomes if err is not None]

    assert len(successes) == 1
    assert len(failures) == 1
    assert isinstance(failures[0], AppError)
    assert failures[0].code == "AUTH_REFRESH_INVALID"

    with session_scope() as session:
        tokens = list(session.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id)))
        assert len(tokens) == 2
        # Because the second worker evaluated the now-revoked token after the first committed,
        # the reuse-revocation rule revoked every refresh token of the user.
        assert all(token.revoked_at is not None for token in tokens)


def test_tc_002_025_concurrent_forgot_password_and_concurrent_reset_password() -> None:
    """TC-002-025: Concurrent forgot-password keeps 1 usable token; concurrent reset wins once."""
    with session_scope() as session:
        user = create_user_row(session, email="concurrent.reset@example.com")
        create_refresh_token_row(session, user_id=user.id)
        user_id = user.id

    def request_reset(db: Session) -> None:
        AuthService().forgot_password(db, ForgotPasswordInput(email="concurrent.reset@example.com"))

    forgot_outcomes = run_concurrent_sessions([request_reset, request_reset])
    assert all(err is None for _, err in forgot_outcomes)

    with session_scope() as session:
        reset_rows = list(
            session.scalars(select(PasswordResetToken).where(PasswordResetToken.user_id == user_id))
        )
        usable_rows = [row for row in reset_rows if row.used_at is None and row.revoked_at is None]
        assert len(reset_rows) == 2
        assert len(usable_rows) == 1

    # Now test two concurrent reset submissions presenting the same valid raw token.
    shared_raw = generate_opaque_token()
    with session_scope() as session:
        session.add(
            PasswordResetToken(
                user_id=user_id,
                token_hash=hash_token(shared_raw),
                expires_at=datetime.now(UTC) + timedelta(minutes=30),
            )
        )

    def submit_reset(db: Session) -> str:
        AuthService().reset_password(
            db, ResetPasswordInput(token=shared_raw, newPassword=OTHER_PASSWORD)
        )
        return "ok"

    reset_outcomes = run_concurrent_sessions([submit_reset, submit_reset])
    ok_count = sum(1 for res, err in reset_outcomes if res == "ok" and err is None)
    invalid_errors = [err for _, err in reset_outcomes if err is not None]

    assert ok_count == 1
    assert len(invalid_errors) == 1
    assert isinstance(invalid_errors[0], AppError)
    assert invalid_errors[0].code == "AUTH_RESET_TOKEN_INVALID"


def test_tc_002_027_concurrent_builder_edit_and_admin_approval_or_rejection() -> None:
    """TC-002-027: Concurrent builder edit and admin approval/rejection lose no field updates."""
    # Scenario A: concurrent edit + admin approval -> fields preserved and status is APPROVED.
    with session_scope() as session:
        b_approve = create_user_row(session, email="race.approve@example.com", role="BUILDER")
        create_builder_profile_row(
            session,
            user_id=b_approve.id,
            headline="Initial Headline",
            skills=["FAQ"],
            approval_status="PENDING",
        )
        approve_id = b_approve.id

    edit_input = BuilderProfileInput(
        headline="Concurrent Edited Headline",
        bio="Updated bio from builder.",
        skills=["RAG", "Webhook Actions"],
        portfolio=[
            PortfolioItemSchema(
                title="Support Bot",
                description="Live escalation support bot.",
                url="https://example.com/support",
            )
        ],
    )

    outcomes_a = run_concurrent_sessions(
        [
            lambda db: BuilderService().upsert_my_profile(db, approve_id, edit_input),
            lambda db: BuilderService().set_approval(db, approve_id, approved=True),
        ]
    )
    assert all(err is None for _, err in outcomes_a)

    with session_scope() as session:
        profile_a = session.get(BuilderProfile, approve_id)
        assert profile_a is not None
        assert profile_a.headline == "Concurrent Edited Headline"
        assert profile_a.skills == ["RAG", "Webhook Actions"]
        # Regardless of commit order (PENDING->edit->APPROVED or PENDING->APPROVED->edit),
        # the state machine requires APPROVED!
        assert profile_a.approval_status == "APPROVED"
        assert profile_a.reviewed_at is not None

    # Scenario B: concurrent edit + admin rejection -> fields preserved; status is REJECTED or
    # PENDING depending on which transaction committed second.
    with session_scope() as session:
        b_reject = create_user_row(session, email="race.reject@example.com", role="BUILDER")
        create_builder_profile_row(
            session,
            user_id=b_reject.id,
            headline="Old Headline",
            skills=["FAQ"],
            approval_status="PENDING",
        )
        reject_id = b_reject.id

    outcomes_b = run_concurrent_sessions(
        [
            lambda db: BuilderService().upsert_my_profile(db, reject_id, edit_input),
            lambda db: BuilderService().set_approval(db, reject_id, approved=False),
        ]
    )
    assert all(err is None for _, err in outcomes_b)

    with session_scope() as session:
        profile_b = session.get(BuilderProfile, reject_id)
        assert profile_b is not None
        assert profile_b.headline == "Concurrent Edited Headline"
        assert profile_b.bio == "Updated bio from builder."
        assert profile_b.skills == ["RAG", "Webhook Actions"]
        assert profile_b.approval_status in {"REJECTED", "PENDING"}
        assert profile_b.reviewed_at is not None


def test_tc_002_028_concurrent_record_rating_preserves_both_reviews() -> None:
    """TC-002-028: Two concurrent record_rating calls serialize and preserve both reviews."""
    with session_scope() as session:
        builder = create_user_row(session, email="concurrent.rating@example.com", role="BUILDER")
        create_builder_profile_row(
            session,
            user_id=builder.id,
            approval_status="APPROVED",
            rating_avg=4.00,
            rating_count=1,
        )
        builder_id = builder.id

    outcomes = run_concurrent_sessions(
        [
            lambda db: BuilderService().record_rating(db, builder_id, 5),
            lambda db: BuilderService().record_rating(db, builder_id, 2),
        ]
    )
    assert all(err is None for _, err in outcomes)

    with session_scope() as session:
        profile = session.get(BuilderProfile, builder_id)
        assert profile is not None
        assert profile.rating_count == 3
        # (4 + 5 + 2) / 3 = 3.666... -> 3.67
        assert float(profile.rating_avg) == 3.67
