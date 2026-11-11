"""`GET /admin/transactions` (007 tasks T020)."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.admin.helpers import PRICE_CENTS, submitted_project
from tests.modules.proposals.helpers import selected_project

TRANSACTIONS = "/api/v1/admin/transactions"


def released_and_open_projects(client: TestClient) -> tuple[str, str]:
    """One approved project (hold, release, fee) and one in progress (hold only)."""
    released = submitted_project(client)
    with session_scope() as db:
        ProjectService().approve(db, released)
    return str(released), str(selected_project())


def test_lists_every_transaction_newest_first(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    released_and_open_projects(client)

    response = client.get(TRANSACTIONS, headers=admin_headers)

    assert response.status_code == 200
    data = response.json()["data"]
    assert [item["type"] for item in data] == [
        "ESCROW_HOLD",
        "TOPUP",
        "PLATFORM_FEE",
        "ESCROW_RELEASE",
        "ESCROW_HOLD",
        "TOPUP",
    ]
    times = [item["createdAt"] for item in data]
    assert times == sorted(times, reverse=True)


def test_user_rows_have_a_user_and_platform_rows_do_not(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    released_and_open_projects(client)

    data = client.get(TRANSACTIONS, headers=admin_headers).json()["data"]

    fee = next(item for item in data if item["type"] == "PLATFORM_FEE")
    release = next(item for item in data if item["type"] == "ESCROW_RELEASE")
    top_up = next(item for item in data if item["type"] == "TOPUP")
    assert "user" not in fee
    assert release["user"] == {
        "id": str(STUB_BUILDER_ID),
        "displayName": "Builder One",
        "role": "BUILDER",
    }
    assert top_up["user"]["id"] == str(STUB_CLIENT_ID)
    assert "projectId" in top_up and top_up["projectId"] is None


def test_filters_alone_and_together(client: TestClient, admin_headers: dict[str, str]) -> None:
    released, in_progress = released_and_open_projects(client)

    def types(**params: str) -> list[str]:
        response = client.get(TRANSACTIONS, params=params, headers=admin_headers)
        assert response.status_code == 200
        return sorted(item["type"] for item in response.json()["data"])

    assert types(type="ESCROW_HOLD") == ["ESCROW_HOLD", "ESCROW_HOLD"]
    assert types(userId=str(STUB_BUILDER_ID)) == ["ESCROW_RELEASE"]
    assert types(projectId=released) == ["ESCROW_HOLD", "ESCROW_RELEASE", "PLATFORM_FEE"]
    assert types(projectId=in_progress, type="ESCROW_HOLD") == ["ESCROW_HOLD"]
    assert types(userId=str(STUB_CLIENT_ID), projectId=released, type="ESCROW_HOLD") == [
        "ESCROW_HOLD"
    ]
    assert types(userId=str(STUB_BUILDER_ID), type="TOPUP") == []


def test_amounts_are_signed(client: TestClient, admin_headers: dict[str, str]) -> None:
    released, _ = released_and_open_projects(client)

    data = client.get(TRANSACTIONS, params={"projectId": released}, headers=admin_headers).json()[
        "data"
    ]

    amounts = {item["type"]: item["amountCents"] for item in data}
    assert amounts["ESCROW_HOLD"] == -PRICE_CENTS
    assert amounts["ESCROW_RELEASE"] + amounts["PLATFORM_FEE"] == PRICE_CENTS


def test_paginates(client: TestClient, admin_headers: dict[str, str]) -> None:
    released_and_open_projects(client)

    response = client.get(TRANSACTIONS, params={"page": 2, "pageSize": 4}, headers=admin_headers)

    assert len(response.json()["data"]) == 2
    assert response.json()["meta"] == {
        "page": 2,
        "pageSize": 4,
        "totalItems": 6,
        "totalPages": 2,
    }


def test_rejects_an_unknown_type(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.get(TRANSACTIONS, params={"type": "GIFT"}, headers=admin_headers)

    assert response.status_code == 400


@pytest.mark.parametrize("role", ["CLIENT", "BUILDER"])
def test_non_admins_are_forbidden(
    client: TestClient, auth_headers: Callable[[str], dict[str, str]], role: str
) -> None:
    response = client.get(TRANSACTIONS, headers=auth_headers(role))

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
