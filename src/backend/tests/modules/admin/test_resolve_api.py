"""`GET /admin/reports` and `POST /admin/reports/{reportId}/resolve` (007 tasks T017)."""

from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_ADMIN_ID, STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.admin.models import ViolationReport
from app.modules.wallet.service import platform_fee_cents
from app.shared.db import session_scope
from tests.modules.admin.helpers import (
    PRICE_CENTS,
    RESOLVE,
    project_status,
    report,
    revision_project,
    submitted_project,
)
from tests.modules.proposals.helpers import selected_project
from tests.modules.wallet.helpers import (
    balance_of,
    count_transactions,
    escrow_status,
    platform_balance,
    total_money,
)

REPORTS = "/api/v1/admin/reports"
CLIENT_BALANCE_AFTER_HOLD = 50000 - PRICE_CENTS


def resolve_path(report_id: object) -> str:
    return f"{REPORTS}/{report_id}/resolve"


def balances() -> tuple[int, int, int, int]:
    with session_scope() as db:
        return (
            balance_of(db, STUB_CLIENT_ID),
            balance_of(db, STUB_BUILDER_ID),
            platform_balance(db),
            total_money(db),
        )


def report_status(report_id: str) -> str:
    with session_scope() as db:
        row = db.get(ViolationReport, UUID(report_id))
        assert row is not None
        return row.status


def test_lists_open_reports_first_then_newest(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    first = report(client, selected_project())
    second = report(client, selected_project())
    third = report(client, selected_project())
    client.post(resolve_path(third["id"]), json=RESOLVE, headers=admin_headers)

    response = client.get(REPORTS, headers=admin_headers)

    assert response.status_code == 200
    assert [item["id"] for item in response.json()["data"]] == [
        second["id"],
        first["id"],
        third["id"],
    ]


def test_filters_by_status_and_paginates(client: TestClient, admin_headers: dict[str, str]) -> None:
    opened = [report(client, selected_project()) for _ in range(3)]
    client.post(resolve_path(opened[0]["id"]), json=RESOLVE, headers=admin_headers)

    open_page = client.get(
        REPORTS, params={"status": "OPEN", "pageSize": 1, "page": 2}, headers=admin_headers
    )
    resolved = client.get(REPORTS, params={"status": "RESOLVED"}, headers=admin_headers)

    assert open_page.json()["meta"] == {
        "page": 2,
        "pageSize": 1,
        "totalItems": 2,
        "totalPages": 2,
    }
    assert open_page.json()["data"][0]["id"] == opened[1]["id"]
    assert [item["id"] for item in resolved.json()["data"]] == [opened[0]["id"]]
    assert resolved.json()["data"][0]["projectTitle"] == "Customer support assistant"
    assert resolved.json()["data"][0]["reporter"]["id"] == str(STUB_CLIENT_ID)


@pytest.mark.parametrize("scenario", [submitted_project, revision_project])
def test_release_pays_the_builder_and_approves_the_project(
    client: TestClient, admin_headers: dict[str, str], scenario: Callable[[TestClient], UUID]
) -> None:
    project_id = scenario(client)
    opened = report(client, project_id)
    client_before, builder_before, platform_before, total_before = balances()

    response = client.post(
        resolve_path(opened["id"]),
        json={"resolution": "RELEASE", "note": "The agent was delivered."},
        headers=admin_headers,
    )

    assert response.status_code == 200
    fee = platform_fee_cents(PRICE_CENTS)
    client_after, builder_after, platform_after, total_after = balances()
    assert client_after == client_before
    assert builder_after == builder_before + PRICE_CENTS - fee
    assert platform_after == platform_before + fee
    assert total_after == total_before
    assert project_status(project_id) == "APPROVED"
    data = response.json()["data"]
    assert data["status"] == "RESOLVED"
    assert data["resolution"] == "RELEASE"
    assert data["resolutionNote"] == "The agent was delivered."
    assert data["resolvedAt"] is not None


def test_release_without_a_submitted_version_changes_nothing(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    project_id = selected_project()
    opened = report(client, project_id)
    before = balances()

    response = client.post(
        resolve_path(opened["id"]),
        json={"resolution": "RELEASE", "note": "Pay the builder."},
        headers=admin_headers,
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"
    assert report_status(opened["id"]) == "OPEN"
    assert project_status(project_id) == "DISPUTED"
    assert balances() == before


def test_refund_returns_the_money_and_cancels_the_project(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    project_id = selected_project()
    opened = report(client, project_id)
    client_before, builder_before, platform_before, total_before = balances()

    response = client.post(resolve_path(opened["id"]), json=RESOLVE, headers=admin_headers)

    assert response.status_code == 200
    assert response.json()["data"]["resolution"] == "REFUND"
    assert balances() == (
        client_before + PRICE_CENTS,
        builder_before,
        platform_before,
        total_before,
    )
    assert client_before == CLIENT_BALANCE_AFTER_HOLD
    assert project_status(project_id) == "CANCELLED"
    with session_scope() as db:
        assert escrow_status(db, project_id) == "REFUNDED"


@pytest.mark.parametrize(
    ("scenario", "previous"),
    [
        (lambda _: selected_project(), "IN_PROGRESS"),
        (submitted_project, "SUBMITTED"),
        (revision_project, "REVISION_REQUESTED"),
    ],
)
def test_dismiss_moves_no_money_and_restores_the_status(
    client: TestClient,
    admin_headers: dict[str, str],
    scenario: Callable[[TestClient], UUID],
    previous: str,
) -> None:
    project_id = scenario(client)
    opened = report(client, project_id)
    before = balances()
    with session_scope() as db:
        transactions_before = count_transactions(db)

    response = client.post(
        resolve_path(opened["id"]),
        json={"resolution": "DISMISS", "note": "No violation found."},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["data"]["resolution"] == "DISMISS"
    assert balances() == before
    with session_scope() as db:
        assert count_transactions(db) == transactions_before
        assert escrow_status(db, project_id) == "HELD"
    assert project_status(project_id) == previous


def test_resolved_report_records_the_admin(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    opened = report(client, selected_project())

    client.post(resolve_path(opened["id"]), json=RESOLVE, headers=admin_headers)

    with session_scope() as db:
        row = db.get(ViolationReport, UUID(opened["id"]))
        assert row is not None
        assert row.resolved_by == STUB_ADMIN_ID
        assert row.resolution_note == RESOLVE["note"]


def test_second_resolve_is_refused(client: TestClient, admin_headers: dict[str, str]) -> None:
    opened = report(client, selected_project())
    client.post(resolve_path(opened["id"]), json=RESOLVE, headers=admin_headers)
    before = balances()

    response = client.post(resolve_path(opened["id"]), json=RESOLVE, headers=admin_headers)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REPORT_ALREADY_RESOLVED"
    assert balances() == before


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"resolution": "REFUND"}, "note"),
        ({"resolution": "REFUND", "note": ""}, "note"),
        ({"resolution": "REFUND", "note": "x" * 2001}, "note"),
        ({"resolution": "PAY", "note": "Pay it."}, "resolution"),
    ],
)
def test_invalid_body_is_rejected(
    client: TestClient, admin_headers: dict[str, str], body: dict, field: str
) -> None:
    opened = report(client, selected_project())

    response = client.post(resolve_path(opened["id"]), json=body, headers=admin_headers)

    assert response.status_code == 400
    assert response.json()["error"]["details"][0]["field"] == field
    assert report_status(opened["id"]) == "OPEN"


def test_unknown_report_is_not_found(client: TestClient, admin_headers: dict[str, str]) -> None:
    response = client.post(resolve_path(uuid4()), json=RESOLVE, headers=admin_headers)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


@pytest.mark.parametrize("role", ["CLIENT", "BUILDER"])
def test_non_admins_are_forbidden(
    client: TestClient, auth_headers: Callable[[str], dict[str, str]], role: str
) -> None:
    opened = report(client, selected_project())

    listed = client.get(REPORTS, headers=auth_headers(role))
    resolved = client.post(resolve_path(opened["id"]), json=RESOLVE, headers=auth_headers(role))

    assert (listed.status_code, resolved.status_code) == (403, 403)
    assert listed.json()["error"]["code"] == resolved.json()["error"]["code"] == "FORBIDDEN"
    assert report_status(opened["id"]) == "OPEN"
