from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.modules.accounts.service import (
    STUB_BLOCKED_CLIENT_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_PENDING_BUILDER_ID,
)
from app.shared.auth import (
    CurrentUser,
    create_access_token,
    decode_access_token,
    get_current_user,
    require_approved_builder,
    require_roles,
)
from app.shared.config import get_settings
from app.shared.errors import AppError, register_error_handlers


def _client() -> TestClient:
    app = FastAPI()
    register_error_handlers(app)

    @app.get("/me")
    def me(user: Annotated[CurrentUser, Depends(get_current_user)]) -> dict[str, str]:
        return {"id": str(user.id), "role": user.role}

    @app.get("/admin-only")
    def admin_only(user: Annotated[CurrentUser, Depends(require_roles("ADMIN"))]) -> None:
        return None

    @app.get("/builders-only")
    def builders_only(user: Annotated[CurrentUser, Depends(require_approved_builder)]) -> None:
        return None

    return TestClient(app)


def _bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_access_token_round_trip_has_only_the_agreed_claims() -> None:
    issued = create_access_token(STUB_CLIENT_ID, "CLIENT")

    claims = jwt.decode(issued.token, options={"verify_signature": False})
    assert set(claims) == {"sub", "role", "iat", "exp"}
    assert issued.expires_in == 15 * 60
    decoded = decode_access_token(issued.token)
    assert decoded.user_id == STUB_CLIENT_ID
    assert decoded.role == "CLIENT"


def test_expired_token_raises_token_expired() -> None:
    issued_long_ago = datetime.now(UTC) - timedelta(hours=1)
    token = create_access_token(STUB_CLIENT_ID, "CLIENT", now=issued_long_ago).token

    with pytest.raises(AppError) as error:
        decode_access_token(token)
    assert error.value.code == "TOKEN_EXPIRED"


@pytest.mark.parametrize(
    "token_factory",
    [
        lambda: "not-a-jwt",
        lambda: jwt.encode({"sub": str(STUB_CLIENT_ID)}, "wrong-secret-with-enough-length-1234"),
        lambda: jwt.encode(
            {"role": "CLIENT", "iat": datetime.now(UTC), "exp": datetime.now(UTC) + timedelta(1)},
            get_settings().jwt_secret.get_secret_value(),
        ),
    ],
    ids=["garbage", "wrong-signature", "missing-sub"],
)
def test_invalid_token_raises_unauthenticated(token_factory: Callable[[], str]) -> None:
    with pytest.raises(AppError) as error:
        decode_access_token(token_factory())
    assert error.value.code == "UNAUTHENTICATED"


def test_missing_token_returns_401_unauthenticated() -> None:
    response = _client().get("/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "UNAUTHENTICATED"


def test_expired_token_returns_401_token_expired() -> None:
    token = create_access_token(STUB_CLIENT_ID, "CLIENT", datetime.now(UTC) - timedelta(1)).token

    response = _client().get("/me", headers=_bearer(token))

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "TOKEN_EXPIRED"


def test_valid_token_loads_the_user() -> None:
    token = create_access_token(STUB_CLIENT_ID, "CLIENT").token

    response = _client().get("/me", headers=_bearer(token))

    assert response.status_code == 200
    assert response.json() == {"id": str(STUB_CLIENT_ID), "role": "CLIENT"}


def test_blocked_user_returns_user_blocked() -> None:
    token = create_access_token(STUB_BLOCKED_CLIENT_ID, "CLIENT").token

    response = _client().get("/me", headers=_bearer(token))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "USER_BLOCKED"


def test_wrong_role_returns_forbidden() -> None:
    token = create_access_token(STUB_CLIENT_ID, "CLIENT").token

    response = _client().get("/admin-only", headers=_bearer(token))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"


def test_pending_builder_is_not_approved() -> None:
    token = create_access_token(STUB_PENDING_BUILDER_ID, "BUILDER").token

    response = _client().get("/builders-only", headers=_bearer(token))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "BUILDER_NOT_APPROVED"


def test_approved_builder_is_allowed() -> None:
    token = create_access_token(STUB_BUILDER_ID, "BUILDER").token

    response = _client().get("/builders-only", headers=_bearer(token))

    assert response.status_code == 200
