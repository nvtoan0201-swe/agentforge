"""`POST /projects/{projectId}/reports` (007 tasks T016)."""

from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from app.modules.accounts.service import (
    STUB_ADMIN_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
)
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.admin.conftest import headers_for
from tests.modules.admin.helpers import (
    REPORT,
    project_status,
    report,
    revision_project,
    submitted_project,
)
from tests.modules.proposals.helpers import selected_project


def reports_path(project_id: UUID) -> str:
    return f"/api/v1/projects/{project_id}/reports"


def post_report(
    client: TestClient, project_id: UUID, body: dict, user_id: UUID = STUB_CLIENT_ID
) -> Response:
    return client.post(reports_path(project_id), json=body, headers=headers_for(user_id))


SCENARIOS: dict[str, Callable[[TestClient], UUID]] = {
    "IN_PROGRESS": lambda _: selected_project(),
    "SUBMITTED": submitted_project,
    "REVISION_REQUESTED": revision_project,
}


@pytest.mark.parametrize("status", list(SCENARIOS))
@pytest.mark.parametrize("reporter", [STUB_CLIENT_ID, STUB_BUILDER_ID], ids=["client", "builder"])
def test_member_reports_and_the_project_becomes_disputed(
    client: TestClient, status: str, reporter: UUID
) -> None:
    project_id = SCENARIOS[status](client)

    response = post_report(client, project_id, REPORT, reporter)

    assert response.status_code == 201
    data = response.json()["data"]
    assert data["projectId"] == str(project_id)
    assert data["projectTitle"] == "Customer support assistant"
    assert data["reporter"]["id"] == str(reporter)
    assert set(data["reporter"]) == {"id", "displayName", "role"}
    assert data["reason"] == "NON_DELIVERY"
    assert data["description"] == REPORT["description"]
    assert data["status"] == "OPEN"
    assert data["resolution"] is None
    assert data["resolutionNote"] is None
    assert data["resolvedAt"] is None
    assert project_status(project_id) == "DISPUTED"


def test_client_cannot_cancel_a_disputed_project(client: TestClient) -> None:
    project_id = selected_project()
    report(client, project_id)

    response = client.post(
        f"/api/v1/projects/{project_id}/cancel", headers=headers_for(STUB_CLIENT_ID)
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"


@pytest.mark.parametrize(
    ("body", "field"),
    [
        ({"description": REPORT["description"]}, "reason"),
        ({**REPORT, "reason": "SPAM"}, "reason"),
        ({**REPORT, "description": "x" * 19}, "description"),
        ({**REPORT, "description": "x" * 2001}, "description"),
    ],
)
def test_invalid_body_is_rejected(client: TestClient, body: dict, field: str) -> None:
    project_id = selected_project()

    response = post_report(client, project_id, body)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert response.json()["error"]["details"][0]["field"] == field
    assert project_status(project_id) == "IN_PROGRESS"


@pytest.mark.parametrize("length", [20, 2000])
def test_description_length_limits_are_accepted(client: TestClient, length: int) -> None:
    response = post_report(client, selected_project(), {**REPORT, "description": "x" * length})

    assert response.status_code == 201


@pytest.mark.parametrize(
    "user_id", [STUB_CLIENT_OTHER_ID, STUB_ADMIN_ID], ids=["other-client", "admin"]
)
def test_non_member_gets_not_found(client: TestClient, user_id: UUID) -> None:
    project_id = selected_project()

    response = post_report(client, project_id, REPORT, user_id)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"
    assert project_status(project_id) == "IN_PROGRESS"


def test_unknown_project_is_not_found(client: TestClient) -> None:
    response = post_report(client, uuid4(), REPORT)

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "NOT_FOUND"


def test_second_report_is_refused(client: TestClient) -> None:
    project_id = selected_project()
    report(client, project_id)

    response = post_report(client, project_id, REPORT, STUB_BUILDER_ID)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "REPORT_ALREADY_OPEN"


def test_approved_project_cannot_be_reported(client: TestClient) -> None:
    project_id = submitted_project(client)
    with session_scope() as db:
        ProjectService().approve(db, project_id)

    response = post_report(client, project_id, REPORT)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"


def test_cancelled_project_cannot_be_reported(client: TestClient) -> None:
    project_id = selected_project()
    with session_scope() as db:
        ProjectService().cancel(db, project_id, STUB_CLIENT_ID)

    response = post_report(client, project_id, REPORT)

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "PROJECT_INVALID_STATE"


def test_refused_report_leaves_no_report_row(
    client: TestClient, admin_headers: dict[str, str]
) -> None:
    project_id = selected_project()
    with session_scope() as db:
        ProjectService().cancel(db, project_id, STUB_CLIENT_ID)
    post_report(client, project_id, REPORT)

    listed = client.get("/api/v1/admin/reports", headers=admin_headers)

    assert listed.json()["meta"]["totalItems"] == 0
