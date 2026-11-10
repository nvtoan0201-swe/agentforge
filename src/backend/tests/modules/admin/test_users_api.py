"""User administration endpoints (007 tasks T010)."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.modules.accounts.models import RefreshToken
from app.modules.accounts.router import REFRESH_COOKIE_NAME, REFRESH_COOKIE_PATH
from app.modules.accounts.service import (
    STUB_BLOCKED_CLIENT_ID,
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
)
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.accounts.helpers import create_refresh_token_row
from tests.modules.admin.conftest import headers_for
from tests.modules.proposals.helpers import selected_project

USERS = "/api/v1/admin/users"
STUB_PASSWORD = "TestPassword123"


def ids(response_json: dict[str, object]) -> set[str]:
    return {item["id"] for item in response_json["data"]}  # type: ignore[attr-defined]


def test_searches_part_of_email_or_display_name(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    by_email = client.get(USERS, params={"q": "CLIENT2@agent"}, headers=admin_headers)
    by_name = client.get(USERS, params={"q": "client tw"}, headers=admin_headers)

    assert ids(by_email.json()) == {str(STUB_CLIENT_OTHER_ID)}
    assert ids(by_name.json()) == {str(STUB_CLIENT_OTHER_ID)}
    assert set(by_email.json()["data"][0]) == {
        "id",
        "email",
        "displayName",
        "role",
        "status",
        "builderApprovalStatus",
        "createdAt",
    }


def test_filters_by_role_and_status(client: TestClient, admin_headers: dict[str, str]) -> None:
    builders = client.get(USERS, params={"role": "BUILDER"}, headers=admin_headers)
    blocked = client.get(USERS, params={"status": "BLOCKED"}, headers=admin_headers)
    both = client.get(USERS, params={"role": "CLIENT", "status": "ACTIVE"}, headers=admin_headers)

    assert {item["role"] for item in builders.json()["data"]} == {"BUILDER"}
    assert builders.json()["meta"]["totalItems"] == 2
    assert {item["builderApprovalStatus"] for item in builders.json()["data"]} == {
        "APPROVED",
        "PENDING",
    }
    assert ids(blocked.json()) == {str(STUB_BLOCKED_CLIENT_ID)}
    assert ids(both.json()) == {str(STUB_CLIENT_ID), str(STUB_CLIENT_OTHER_ID)}


def test_paginates_users(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.get(USERS, params={"page": 2, "pageSize": 4}, headers=admin_headers)

    assert len(response.json()["data"]) == 2
    assert response.json()["meta"] == {
        "page": 2,
        "pageSize": 4,
        "totalItems": 6,
        "totalPages": 2,
    }


def test_rejects_a_search_longer_than_100_characters(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    accepted = client.get(USERS, params={"q": "a" * 100}, headers=admin_headers)
    rejected = client.get(USERS, params={"q": "a" * 101}, headers=admin_headers)

    assert accepted.status_code == 200
    assert rejected.status_code == 400
    assert rejected.json()["error"]["code"] == "VALIDATION_FAILED"


def test_block_revokes_sessions_and_refuses_the_next_request(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    with session_scope() as db:
        raw_token, _ = create_refresh_token_row(db, user_id=STUB_CLIENT_OTHER_ID)
    user_headers = headers_for(STUB_CLIENT_OTHER_ID)
    assert client.get("/api/v1/users/me", headers=user_headers).status_code == 200

    response = client.post(f"{USERS}/{STUB_CLIENT_OTHER_ID}/block", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "BLOCKED"
    assert response.json()["data"]["id"] == str(STUB_CLIENT_OTHER_ID)
    with session_scope() as db:
        revoked = db.scalars(
            select(RefreshToken.revoked_at).where(RefreshToken.user_id == STUB_CLIENT_OTHER_ID)
        ).all()
    assert revoked and all(value is not None for value in revoked)
    next_request = client.get("/api/v1/users/me", headers=user_headers)
    assert next_request.status_code == 403
    assert next_request.json()["error"]["code"] == "USER_BLOCKED"
    client.cookies.set(REFRESH_COOKIE_NAME, raw_token, path=REFRESH_COOKIE_PATH)
    assert client.post("/api/v1/auth/refresh").status_code == 401
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "stub-client2@agentforge.test", "password": STUB_PASSWORD},
    )
    assert login.json()["error"]["code"] == "USER_BLOCKED"


def test_unblock_restores_sign_in(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.post(f"{USERS}/{STUB_BLOCKED_CLIENT_ID}/unblock", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "ACTIVE"
    login = client.post(
        "/api/v1/auth/login",
        json={"email": "stub-blocked@agentforge.test", "password": STUB_PASSWORD},
    )
    assert login.status_code == 200


def test_blocking_a_client_keeps_the_project_status(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    project_id = selected_project()

    response = client.post(f"{USERS}/{STUB_CLIENT_ID}/block", headers=admin_headers)

    assert response.status_code == 200
    with session_scope() as db:
        assert ProjectService().get_project(db, project_id).status == "IN_PROGRESS"


@pytest.mark.parametrize("action", ["block", "unblock"])
def test_unknown_user_is_not_found(
    client: TestClient, admin_headers: dict[str, str], action: str
) -> None:
    response = client.post(
        f"{USERS}/00000000-0000-4000-8000-0000000000ff/{action}", headers=admin_headers
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize("role", ["CLIENT", "BUILDER"])
@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", USERS),
        ("POST", f"{USERS}/{STUB_CLIENT_OTHER_ID}/block"),
        ("POST", f"{USERS}/{STUB_BLOCKED_CLIENT_ID}/unblock"),
    ],
)
def test_non_admins_are_forbidden(
    client: TestClient,
    auth_headers: Callable[[str], dict[str, str]],
    role: str,
    method: str,
    path: str,
) -> None:
    response = client.request(method, path, headers=auth_headers(role))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
