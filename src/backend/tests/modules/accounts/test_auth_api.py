"""Auth, session rotation, password reset and security tests (TC-002-001..013, 017, 022)."""

import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.models import PasswordResetToken, RefreshToken, User
from app.modules.accounts.router import REFRESH_COOKIE_NAME, REFRESH_COOKIE_PATH
from app.modules.accounts.schemas import ForgotPasswordInput, LoginInput, ResetPasswordInput
from app.modules.accounts.service import (
    ACCOUNT_LOCK_DURATION,
    FAILED_LOGIN_WINDOW,
    AuthService,
    UserService,
    generate_opaque_token,
    hash_token,
    verify_password,
)
from app.shared.auth import JWT_ALGORITHM
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.events import UserRegistered, clear_subscribers, subscribe
from tests.modules.accounts.helpers import (
    DEFAULT_PASSWORD,
    OTHER_PASSWORD,
    bearer_for,
    create_refresh_token_row,
    create_user_row,
)


def _set_client_refresh_cookie(client: TestClient, raw_token: str) -> None:
    client.cookies.clear()
    client.cookies.set(REFRESH_COOKIE_NAME, raw_token, path=REFRESH_COOKIE_PATH)


def test_tc_002_001_register_client_returns_session_and_sets_httponly_cookie(
    client: TestClient,
) -> None:
    """TC-002-001: Client registration returns ACTIVE account, minimal JWT and refresh cookie."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "Alice.Client@Example.com",
            "password": DEFAULT_PASSWORD,
            "displayName": "Alice Client",
            "role": "CLIENT",
        },
    )
    assert response.status_code == 201, response.text
    body = response.json()["data"]
    assert body["expiresIn"] == get_settings().jwt_access_ttl_minutes * 60
    assert body["user"]["email"] == "alice.client@example.com"
    assert body["user"]["displayName"] == "Alice Client"
    assert body["user"]["role"] == "CLIENT"
    assert body["user"]["status"] == "ACTIVE"
    assert body["user"]["builderApprovalStatus"] is None

    # Access token claims contain only sub, role, iat, exp (no email or PII).
    claims = jwt.decode(
        body["accessToken"],
        get_settings().jwt_secret.get_secret_value(),
        algorithms=[JWT_ALGORITHM],
    )
    assert set(claims) == {"sub", "role", "iat", "exp"}
    assert claims["sub"] == body["user"]["id"]
    assert claims["role"] == "CLIENT"

    set_cookie = response.headers.get("set-cookie", "")
    assert f"{REFRESH_COOKIE_NAME}=" in set_cookie
    assert "HttpOnly" in set_cookie
    assert f"Path={REFRESH_COOKIE_PATH}" in set_cookie
    assert "SameSite=strict" in set_cookie

    raw_refresh = response.cookies.get(REFRESH_COOKIE_NAME)
    assert raw_refresh is not None

    with session_scope() as session:
        stored_tokens = list(session.scalars(select(RefreshToken)))
        assert len(stored_tokens) == 1
        assert stored_tokens[0].token_hash == hash_token(raw_refresh)
        assert stored_tokens[0].token_hash != raw_refresh


def test_tc_002_002_register_duplicate_email_case_insensitive(client: TestClient) -> None:
    """TC-002-002: Duplicate email in another case returns AUTH_EMAIL_TAKEN."""
    with session_scope() as session:
        create_user_row(session, email="taken@example.com", display_name="First")

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "TAKEN@Example.COM",
            "password": DEFAULT_PASSWORD,
            "displayName": "Second",
            "role": "CLIENT",
        },
    )
    assert response.status_code == 409
    assert response.json()["error"]["code"] == "AUTH_EMAIL_TAKEN"

    with session_scope() as session:
        count = session.scalar(select(func.count()).select_from(User))
        assert count == 1


@pytest.mark.parametrize(
    "weak_password",
    [
        "Short1",
        "onlyletters",
        "1234567890",
    ],
)
def test_tc_002_003_register_weak_password_rejected(
    client: TestClient,
    weak_password: str,
) -> None:
    """TC-002-003: Password <8 chars or missing letter/digit returns VALIDATION_FAILED."""
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "visitor@example.com",
            "password": weak_password,
            "displayName": "Visitor",
            "role": "CLIENT",
        },
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"

    with session_scope() as session:
        assert session.scalar(select(func.count()).select_from(User)) == 0


def test_tc_002_004_login_resets_failed_count_and_returns_session(client: TestClient) -> None:
    """TC-002-004: Valid credentials reset failed-login count and issue token + cookie."""
    now = datetime.now(UTC)
    with session_scope() as session:
        user = create_user_row(
            session,
            email="active@example.com",
            failed_login_count=3,
            failed_login_window_started_at=now - timedelta(minutes=2),
        )
        user_id = user.id

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "Active@Example.com", "password": DEFAULT_PASSWORD},
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["accessToken"]
    assert data["user"]["id"] == str(user_id)
    assert response.cookies.get(REFRESH_COOKIE_NAME)

    with session_scope() as session:
        reloaded = session.get(User, user_id)
        assert reloaded is not None
        assert reloaded.failed_login_count == 0
        assert reloaded.failed_login_window_started_at is None
        assert reloaded.locked_until is None


def test_tc_002_005_unknown_email_and_wrong_password_return_identical_error_shape(
    client: TestClient,
) -> None:
    """TC-002-005: Unknown email and wrong password return the exact same 401 error shape."""
    with session_scope() as session:
        create_user_row(session, email="known@example.com")

    unknown_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "missing@example.com", "password": "WrongPassword1"},
    )
    wrong_pw_resp = client.post(
        "/api/v1/auth/login",
        json={"email": "known@example.com", "password": "WrongPassword1"},
    )

    assert unknown_resp.status_code == 401
    assert wrong_pw_resp.status_code == 401
    unknown_err = unknown_resp.json()["error"]
    wrong_pw_err = wrong_pw_resp.json()["error"]
    assert set(unknown_err) == set(wrong_pw_err) == {"code", "message", "details", "traceId"}
    assert unknown_err["code"] == wrong_pw_err["code"] == "AUTH_INVALID_CREDENTIALS"
    assert unknown_err["message"] == wrong_pw_err["message"]
    assert unknown_err["details"] == wrong_pw_err["details"] == []
    assert unknown_err["traceId"] and wrong_pw_err["traceId"]


def test_tc_002_006_five_failed_sign_ins_lock_account_without_extending_on_further_wrong_attempts(
    client: TestClient,
) -> None:
    """TC-002-006: 5 failures in 15m lock for 15m; further wrong passwords do not extend lock;
    even the correct password while locked returns the generic AUTH_INVALID_CREDENTIALS."""
    with session_scope() as session:
        user = create_user_row(session, email="lockme@example.com")
        user_id = user.id

    for _ in range(5):
        resp = client.post(
            "/api/v1/auth/login",
            json={"email": "lockme@example.com", "password": "WrongPassword1"},
        )
        assert resp.status_code == 401
        assert resp.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"

    with session_scope() as session:
        locked_user = session.get(User, user_id)
        assert locked_user is not None
        assert locked_user.failed_login_count == 5
        assert locked_user.locked_until is not None
        initial_locked_until = locked_user.locked_until

    # 6th wrong attempt while locked does NOT extend locked_until and returns generic 401.
    sixth = client.post(
        "/api/v1/auth/login",
        json={"email": "lockme@example.com", "password": "AnotherWrongPassword2"},
    )
    assert sixth.status_code == 401
    assert sixth.json()["error"]["code"] == "AUTH_INVALID_CREDENTIALS"

    with session_scope() as session:
        after_sixth = session.get(User, user_id)
        assert after_sixth is not None
        assert after_sixth.failed_login_count == 5
        assert after_sixth.locked_until == initial_locked_until

    # The correct password while locked gets the same response as a wrong one.
    correct_while_locked = client.post(
        "/api/v1/auth/login",
        json={"email": "lockme@example.com", "password": DEFAULT_PASSWORD},
    )
    assert correct_while_locked.status_code == 401
    assert correct_while_locked.json()["error"] == {
        **sixth.json()["error"],
        "traceId": correct_while_locked.json()["error"]["traceId"],
    }


def test_tc_002_007_blocked_user_rejected_with_user_blocked_and_refresh_tokens_revoked(
    client: TestClient,
) -> None:
    """TC-002-007: Blocking revokes refresh tokens and rejects valid JWT with USER_BLOCKED."""
    with session_scope() as session:
        user = create_user_row(session, email="toblock@example.com")
        create_refresh_token_row(session, user_id=user.id)
        create_refresh_token_row(session, user_id=user.id)
        headers = bearer_for(user)
        user_id = user.id

    with session_scope() as session:
        UserService().block_user(session, user_id)

    me_resp = client.get("/api/v1/users/me", headers=headers)
    assert me_resp.status_code == 403
    assert me_resp.json()["error"]["code"] == "USER_BLOCKED"

    with session_scope() as session:
        tokens = list(session.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id)))
        assert len(tokens) == 2
        assert all(token.revoked_at is not None for token in tokens)

    # Also verify scenario.blocked_user holding an unrevoked token gets revoked on /auth/refresh.
    with session_scope() as session:
        blocked = create_user_row(session, email="scenario.blocked@example.com", status="BLOCKED")
        raw_token, _ = create_refresh_token_row(session, user_id=blocked.id)
        blocked_id = blocked.id

    _set_client_refresh_cookie(client, raw_token)
    refresh_resp = client.post("/api/v1/auth/refresh")
    assert refresh_resp.status_code == 403
    assert refresh_resp.json()["error"]["code"] == "USER_BLOCKED"

    with session_scope() as session:
        blocked_tokens = list(
            session.scalars(select(RefreshToken).where(RefreshToken.user_id == blocked_id))
        )
        assert all(token.revoked_at is not None for token in blocked_tokens)


def test_tc_002_008_refresh_rotates_token_and_links_replaced_by_id(client: TestClient) -> None:
    """TC-002-008: Valid refresh cookie rotates token and links old.replaced_by_id -> new.id."""
    with session_scope() as session:
        user = create_user_row(session, email="rotate@example.com")
        old_raw, old_row = create_refresh_token_row(session, user_id=user.id)
        old_id = old_row.id

    _set_client_refresh_cookie(client, old_raw)
    response = client.post("/api/v1/auth/refresh")
    assert response.status_code == 200, response.text
    new_raw = response.cookies.get(REFRESH_COOKIE_NAME)
    assert new_raw is not None
    assert new_raw != old_raw

    with session_scope() as session:
        old_reloaded = session.get(RefreshToken, old_id)
        new_row = session.scalar(
            select(RefreshToken).where(RefreshToken.token_hash == hash_token(new_raw))
        )
        assert old_reloaded is not None
        assert new_row is not None
        assert old_reloaded.revoked_at is not None
        assert old_reloaded.replaced_by_id == new_row.id
        assert new_row.revoked_at is None


def test_tc_002_009_reusing_rotated_refresh_token_revokes_all_user_sessions(
    client: TestClient,
) -> None:
    """TC-002-009: Replaying a rotated token returns AUTH_REFRESH_INVALID and revokes all."""
    with session_scope() as session:
        user = create_user_row(session, email="reuse@example.com")
        first_raw, _ = create_refresh_token_row(session, user_id=user.id)
        other_device_raw, _ = create_refresh_token_row(session, user_id=user.id)
        user_id = user.id

    _set_client_refresh_cookie(client, first_raw)
    rotated = client.post("/api/v1/auth/refresh")
    assert rotated.status_code == 200
    assert rotated.cookies.get(REFRESH_COOKIE_NAME) != other_device_raw

    # Replay the already-rotated first_raw token.
    _set_client_refresh_cookie(client, first_raw)
    replay = client.post("/api/v1/auth/refresh")
    assert replay.status_code == 401
    assert replay.json()["error"]["code"] == "AUTH_REFRESH_INVALID"

    with session_scope() as session:
        all_tokens = list(
            session.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id))
        )
        assert len(all_tokens) == 3
        assert all(t.revoked_at is not None for t in all_tokens)


def test_tc_002_010_logout_revokes_current_token_and_clears_cookie(client: TestClient) -> None:
    """TC-002-010: Logout revokes the current refresh token and clears the af_refresh cookie."""
    with session_scope() as session:
        user = create_user_row(session, email="logout@example.com")
        raw_token, row = create_refresh_token_row(session, user_id=user.id)
        token_id = row.id

    _set_client_refresh_cookie(client, raw_token)
    response = client.post("/api/v1/auth/logout")
    assert response.status_code == 204
    set_cookie = response.headers.get("set-cookie", "")
    assert f"{REFRESH_COOKIE_NAME}=" in set_cookie
    assert "Max-Age=0" in set_cookie

    with session_scope() as session:
        reloaded = session.get(RefreshToken, token_id)
        assert reloaded is not None
        assert reloaded.revoked_at is not None


def test_tc_002_011_forgot_password_always_returns_204_and_creates_hashed_token_only_for_known_user(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """TC-002-011: Known and unknown emails return 204; only known gets hashed token."""
    with session_scope() as session:
        user = create_user_row(session, email="resetme@example.com")
        user_id = user.id

    unknown_resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "nobody@example.com"},
    )
    known_resp = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "ResetMe@Example.com"},
    )
    assert unknown_resp.status_code == 204
    assert known_resp.status_code == 204

    with session_scope() as session:
        tokens = list(session.scalars(select(PasswordResetToken)))
        assert len(tokens) == 1
        assert tokens[0].user_id == user_id
        assert len(tokens[0].token_hash) == 64

    # Verify APP_ENV=development writes the reset URL to INFO log and revokes older usable token.
    dev_settings = get_settings().model_copy(update={"app_env": "development"})
    monkeypatch.setattr("app.modules.accounts.service.get_settings", lambda: dev_settings)
    with caplog.at_level(logging.INFO, logger="app.modules.accounts.service"), session_scope() as s:
        AuthService().forgot_password(s, ForgotPasswordInput(email="resetme@example.com"))

    assert "/reset-password?token=" in caplog.text
    with session_scope() as session:
        all_reset = list(
            session.scalars(select(PasswordResetToken).where(PasswordResetToken.user_id == user_id))
        )
        usable = [t for t in all_reset if t.used_at is None and t.revoked_at is None]
        assert len(all_reset) == 2
        assert len(usable) == 1


def test_tc_002_012_reset_password_rejects_unknown_expired_or_used_token(
    client: TestClient,
) -> None:
    """TC-002-012: Expired, used or unknown reset token returns AUTH_RESET_TOKEN_INVALID."""
    now = datetime.now(UTC)
    expired_raw = generate_opaque_token()
    used_raw = generate_opaque_token()

    with session_scope() as session:
        user = create_user_row(session, email="unchanged@example.com")
        user_id = user.id
        original_hash = user.password_hash
        session.add_all(
            [
                PasswordResetToken(
                    user_id=user_id,
                    token_hash=hash_token(expired_raw),
                    expires_at=now - timedelta(minutes=1),
                ),
                PasswordResetToken(
                    user_id=user_id,
                    token_hash=hash_token(used_raw),
                    expires_at=now + timedelta(minutes=20),
                    used_at=now - timedelta(minutes=2),
                ),
            ]
        )

    for invalid_token in (generate_opaque_token(), expired_raw, used_raw):
        resp = client.post(
            "/api/v1/auth/reset-password",
            json={"token": invalid_token, "newPassword": OTHER_PASSWORD},
        )
        assert resp.status_code == 400
        assert resp.json()["error"]["code"] == "AUTH_RESET_TOKEN_INVALID"

    with session_scope() as session:
        reloaded = session.get(User, user_id)
        assert reloaded is not None
        assert reloaded.password_hash == original_hash


def test_tc_002_013_reset_password_marks_token_used_and_revokes_all_refresh_tokens(
    client: TestClient,
) -> None:
    """TC-002-013: Valid reset updates password, marks token used and revokes all sessions."""
    raw_reset = generate_opaque_token()
    with session_scope() as session:
        user = create_user_row(session, email="validreset@example.com")
        user_id = user.id
        create_refresh_token_row(session, user_id=user_id)
        create_refresh_token_row(session, user_id=user_id)
        reset_row = PasswordResetToken(
            user_id=user_id,
            token_hash=hash_token(raw_reset),
            expires_at=datetime.now(UTC) + timedelta(minutes=30),
        )
        session.add(reset_row)
        session.flush()
        reset_id = reset_row.id

    resp = client.post(
        "/api/v1/auth/reset-password",
        json={"token": raw_reset, "newPassword": OTHER_PASSWORD},
    )
    assert resp.status_code == 204

    with session_scope() as session:
        updated_user = session.get(User, user_id)
        updated_reset = session.get(PasswordResetToken, reset_id)
        refresh_rows = list(
            session.scalars(select(RefreshToken).where(RefreshToken.user_id == user_id))
        )
        assert updated_user is not None
        assert verify_password(updated_user.password_hash, OTHER_PASSWORD)
        assert updated_reset is not None and updated_reset.used_at is not None
        assert len(refresh_rows) == 2
        assert all(row.revoked_at is not None for row in refresh_rows)


def test_tc_002_017_register_publishes_user_registered_event_once_and_rolls_back(
    client: TestClient,
) -> None:
    """TC-002-017: Registration publishes UserRegistered(user_id, role) once in transaction."""
    received: list[UserRegistered] = []

    def on_registered(_db: Session, event: UserRegistered) -> None:
        received.append(event)

    clear_subscribers()
    subscribe(UserRegistered, on_registered)
    try:
        resp = client.post(
            "/api/v1/auth/register",
            json={
                "email": "builder.event@example.com",
                "password": DEFAULT_PASSWORD,
                "displayName": "Event Builder",
                "role": "BUILDER",
            },
        )
        assert resp.status_code == 201
        created_id = UUID(resp.json()["data"]["user"]["id"])
        assert len(received) == 1
        assert received[0].user_id == created_id
        assert received[0].role == "BUILDER"

        # If a subscriber fails, the registration transaction rolls back completely.
        clear_subscribers()

        def failing_subscriber(_db: Session, _event: UserRegistered) -> None:
            raise RuntimeError("wallet setup failed")

        subscribe(UserRegistered, failing_subscriber)
        with pytest.raises(RuntimeError, match="wallet setup failed"):
            client.post(
                "/api/v1/auth/register",
                json={
                    "email": "rollback@example.com",
                    "password": DEFAULT_PASSWORD,
                    "displayName": "Rollback User",
                    "role": "CLIENT",
                },
            )
        with session_scope() as session:
            rolled_back = session.scalar(select(User).where(User.email == "rollback@example.com"))
            assert rolled_back is None
    finally:
        clear_subscribers()


def test_tc_002_022_expired_failure_window_or_expired_lock_is_cleared_before_next_attempt() -> None:
    """TC-002-022: Stale 15m window or expired lock clears old fields before next attempt."""
    t0 = datetime(2026, 11, 4, 12, 0, tzinfo=UTC)

    with session_scope() as session:
        stale_window_user = create_user_row(
            session,
            email="stale.window@example.com",
            failed_login_count=4,
            failed_login_window_started_at=t0,
        )
        stale_id = stale_window_user.id

    # Exactly 15 minutes later, a wrong password clears the old count=4 instead of locking!
    t1 = t0 + FAILED_LOGIN_WINDOW
    with session_scope() as session, pytest.raises(AppError) as exc_info:
        AuthService().login(
            session,
            LoginInput(email="stale.window@example.com", password="WrongPassword1"),
            now=t1,
        )
    assert exc_info.value.code == "AUTH_INVALID_CREDENTIALS"

    with session_scope() as session:
        reloaded = session.get(User, stale_id)
        assert reloaded is not None
        assert reloaded.failed_login_count == 1
        assert reloaded.failed_login_window_started_at == t1
        assert reloaded.locked_until is None

    # Expired lock: wrong password clears locked_until and starts count=1; right password signs in.
    with session_scope() as session:
        expired_lock_user = create_user_row(
            session,
            email="expired.lock@example.com",
            failed_login_count=5,
            failed_login_window_started_at=t0,
            locked_until=t0 + ACCOUNT_LOCK_DURATION,
        )
        expired_id = expired_lock_user.id

    t_after_lock = t0 + ACCOUNT_LOCK_DURATION
    with session_scope() as session, pytest.raises(AppError):
        AuthService().login(
            session,
            LoginInput(email="expired.lock@example.com", password="WrongPassword1"),
            now=t_after_lock,
        )

    with session_scope() as session:
        after_wrong = session.get(User, expired_id)
        assert after_wrong is not None
        assert after_wrong.locked_until is None
        assert after_wrong.failed_login_count == 1

        issued = AuthService().login(
            session,
            LoginInput(email="expired.lock@example.com", password=DEFAULT_PASSWORD),
            now=t_after_lock + timedelta(seconds=5),
        )
        assert issued.auth_result.user.id == expired_id
        assert after_wrong.failed_login_count == 0
        assert after_wrong.failed_login_window_started_at is None


def test_auth_endpoints_enforce_ten_requests_per_minute_per_ip(client: TestClient) -> None:
    """Rate limit (api-conventions.md, Section 7): 11th auth call in 60s returns 429."""
    for _ in range(10):
        resp = client.post(
            "/api/v1/auth/forgot-password",
            json={"email": "ratelimit@example.com"},
        )
        assert resp.status_code == 204

    eleventh = client.post(
        "/api/v1/auth/forgot-password",
        json={"email": "ratelimit@example.com"},
    )
    assert eleventh.status_code == 429
    assert eleventh.json()["error"]["code"] == "RATE_LIMITED"
    assert "Retry-After" in eleventh.headers


def test_reset_password_service_rejects_revoked_token() -> None:
    now = datetime.now(UTC)
    raw = generate_opaque_token()
    with session_scope() as session:
        user = create_user_row(session, email="revoked.reset@example.com")
        session.add(
            PasswordResetToken(
                user_id=user.id,
                token_hash=hash_token(raw),
                expires_at=now + timedelta(minutes=20),
                revoked_at=now - timedelta(seconds=10),
            )
        )
        session.flush()
        with pytest.raises(AppError) as exc_info:
            AuthService().reset_password(
                session,
                ResetPasswordInput(token=raw, newPassword=OTHER_PASSWORD),
                now=now,
            )
        assert exc_info.value.code == "AUTH_RESET_TOKEN_INVALID"
