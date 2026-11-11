"""Project scenarios for the violation report tests (AF-56)."""

from uuid import UUID

from fastapi.testclient import TestClient

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.admin.conftest import headers_for
from tests.modules.proposals.helpers import BODY, selected_project

PRICE_CENTS = BODY["priceCents"]
REPORT = {"reason": "NON_DELIVERY", "description": "The builder has not replied for two weeks."}
RESOLVE = {"resolution": "REFUND", "note": "The builder did not deliver."}


def submitted_project(client: TestClient) -> UUID:
    """An IN_PROGRESS project whose builder submitted version 1 through the agents API."""
    project_id = selected_project()
    path = f"/api/v1/projects/{project_id}/agent"
    builder = headers_for(STUB_BUILDER_ID)
    config = {"name": "Bakery assistant", "instructions": "Answer from the bakery documents."}
    assert client.put(f"{path}/draft", headers=builder, json={"config": config}).status_code == 200
    assert client.post(f"{path}/submit", headers=builder).status_code == 201
    return project_id


def revision_project(client: TestClient) -> UUID:
    project_id = submitted_project(client)
    with session_scope() as db:
        ProjectService().request_changes(db, project_id)
    return project_id


def report(client: TestClient, project_id: UUID, user_id: UUID = STUB_CLIENT_ID) -> dict:
    response = client.post(
        f"/api/v1/projects/{project_id}/reports", json=REPORT, headers=headers_for(user_id)
    )
    assert response.status_code == 201, response.text
    return response.json()["data"]


def project_status(project_id: UUID) -> str:
    with session_scope() as db:
        return ProjectService().get_project(db, project_id).status
