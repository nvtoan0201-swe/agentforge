"""Builder approval endpoints (007 tasks T009)."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import update

from app.modules.accounts.models import BuilderProfile
from app.modules.accounts.service import (
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_PENDING_BUILDER_ID,
)
from app.shared.db import session_scope
from tests.modules.accounts.helpers import create_builder_profile_row, create_user_row

BUILDERS = "/api/v1/admin/builders"


def set_status(user_id: object, status: str) -> None:
    with session_scope() as db:
        db.execute(
            update(BuilderProfile)
            .where(BuilderProfile.user_id == user_id)
            .values(approval_status=status)
        )


def add_builders(count: int, status: str = "PENDING") -> None:
    with session_scope() as db:
        for index in range(count):
            user = create_user_row(db, email=f"extra{index}@example.com", role="BUILDER")
            create_builder_profile_row(db, user_id=user.id, approval_status=status)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("status", "expected"),
    [("PENDING", STUB_PENDING_BUILDER_ID), ("APPROVED", STUB_BUILDER_ID)],
)
def test_lists_builders_by_approval_status(
    client: TestClient, admin_headers: dict[str, str], status: str, expected: object
) -> None:
    response = client.get(BUILDERS, params={"approvalStatus": status}, headers=admin_headers)

    assert response.status_code == 200
    body = response.json()
    assert [item["user"]["id"] for item in body["data"]] == [str(expected)]
    assert body["data"][0]["approvalStatus"] == status
    assert set(body["data"][0]) == {
        "user",
        "headline",
        "bio",
        "skills",
        "portfolio",
        "approvalStatus",
        "ratingAvg",
        "ratingCount",
        "updatedAt",
    }


def test_lists_rejected_and_all_builders(client: TestClient, admin_headers: dict[str, str]) -> None:
    set_status(STUB_PENDING_BUILDER_ID, "REJECTED")

    rejected = client.get(BUILDERS, params={"approvalStatus": "REJECTED"}, headers=admin_headers)
    every = client.get(BUILDERS, headers=admin_headers)

    assert [item["user"]["id"] for item in rejected.json()["data"]] == [
        str(STUB_PENDING_BUILDER_ID)
    ]
    assert every.json()["meta"]["totalItems"] == 2


def test_paginates_builders(client: TestClient, admin_headers: dict[str, str]) -> None:
    add_builders(3)

    response = client.get(
        BUILDERS,
        params={"approvalStatus": "PENDING", "page": 2, "pageSize": 3},
        headers=admin_headers,
    )

    assert len(response.json()["data"]) == 1
    assert response.json()["meta"] == {
        "page": 2,
        "pageSize": 3,
        "totalItems": 4,
        "totalPages": 2,
    }


def test_rejects_an_unknown_approval_status(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    response = client.get(BUILDERS, params={"approvalStatus": "BANNED"}, headers=admin_headers)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"


@pytest.mark.parametrize("start", ["PENDING", "REJECTED"])
def test_approves_a_pending_or_rejected_builder(
    client: TestClient, admin_headers: dict[str, str], start: str
) -> None:
    set_status(STUB_PENDING_BUILDER_ID, start)

    response = client.post(f"{BUILDERS}/{STUB_PENDING_BUILDER_ID}/approve", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["data"]["approvalStatus"] == "APPROVED"
    assert response.json()["data"]["user"]["id"] == str(STUB_PENDING_BUILDER_ID)


def test_rejects_a_pending_builder(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.post(f"{BUILDERS}/{STUB_PENDING_BUILDER_ID}/reject", headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["data"]["approvalStatus"] == "REJECTED"


def test_cannot_reject_an_approved_builder(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    response = client.post(f"{BUILDERS}/{STUB_BUILDER_ID}/reject", headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "CONFLICT"


@pytest.mark.parametrize("action", ["approve", "reject"])
@pytest.mark.parametrize(
    "user_id", [STUB_CLIENT_ID, "00000000-0000-4000-8000-0000000000ff"], ids=["client", "unknown"]
)
def test_unknown_user_or_client_is_not_found(
    client: TestClient, admin_headers: dict[str, str], action: str, user_id: object
) -> None:
    response = client.post(f"{BUILDERS}/{user_id}/{action}", headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize("role", ["CLIENT", "BUILDER"])
@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("GET", BUILDERS),
        ("POST", f"{BUILDERS}/{STUB_PENDING_BUILDER_ID}/approve"),
        ("POST", f"{BUILDERS}/{STUB_PENDING_BUILDER_ID}/reject"),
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
