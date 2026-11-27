"""T008: only the project's client chats, approves and requests changes; everyone else is
refused without learning whether the project or the session exists (FR-001, FR-008)."""

from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from tests.modules.proposals.helpers import selected_project
from tests.modules.testchat.conftest import AuthHeaders, SubmitVersion
from tests.modules.testchat.helpers import base, error_code, open_session, send

SESSION = "00000000-0000-4000-8000-000000000001"

# (method, path under /projects/{id}, JSON body) of the client-only operations
CLIENT_ONLY = [
    ("GET", "/chat/sessions", None),
    ("POST", "/chat/sessions", None),
    ("GET", f"/chat/sessions/{SESSION}/messages", None),
    ("POST", f"/chat/sessions/{SESSION}/messages", {"content": "Hello?"}),
    ("POST", "/approve", None),
    ("POST", "/request-changes", {"feedback": "Fix it."}),
]
NOTES = [("GET", "/notes", None), ("POST", "/notes", {"content": "Hello."})]


def _call(
    client: TestClient,
    project_id: UUID,
    operation: tuple[str, str, dict[str, str] | None],
    headers: dict[str, str] | None = None,
) -> tuple[int, str]:
    method, path, body = operation
    response = client.request(method, base(project_id) + path, headers=headers, json=body)
    return response.status_code, error_code(response)


def test_the_eight_operations_of_the_contract_are_served() -> None:
    operations = {
        operation["operationId"]
        for path in create_app().openapi()["paths"].values()
        for operation in path.values()
        if "testchat" in operation.get("tags", [])
    }

    assert operations == {
        "listChatSessions",
        "openChatSession",
        "listChatMessages",
        "sendChatMessage",
        "approveProject",
        "requestChanges",
        "listProjectNotes",
        "addProjectNote",
    }


@pytest.mark.parametrize("operation", CLIENT_ONLY)
@pytest.mark.parametrize("role", ["BUILDER", "ADMIN"])
def test_other_roles_are_forbidden(
    client: TestClient,
    submitted: UUID,
    auth_headers: AuthHeaders,
    role: str,
    operation: tuple[str, str, dict[str, str] | None],
) -> None:
    assert _call(client, submitted, operation, auth_headers(role)) == (403, "FORBIDDEN")


@pytest.mark.parametrize("operation", CLIENT_ONLY + NOTES)
def test_an_outsider_gets_not_found(
    client: TestClient,
    submitted: UUID,
    outsider_headers: dict[str, str],
    operation: tuple[str, str, dict[str, str] | None],
) -> None:
    assert _call(client, submitted, operation, outsider_headers) == (404, "NOT_FOUND")


@pytest.mark.parametrize("operation", CLIENT_ONLY + NOTES)
def test_a_missing_project_gets_not_found(
    client: TestClient,
    client_headers: dict[str, str],
    operation: tuple[str, str, dict[str, str] | None],
) -> None:
    assert _call(client, uuid4(), operation, client_headers) == (404, "NOT_FOUND")


@pytest.mark.parametrize("operation", CLIENT_ONLY + NOTES)
def test_unauthenticated_requests_are_refused(
    client: TestClient,
    submitted: UUID,
    operation: tuple[str, str, dict[str, str] | None],
) -> None:
    assert _call(client, submitted, operation) == (401, "UNAUTHENTICATED")


def test_a_session_of_another_project_is_not_found(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    submit_version: SubmitVersion,
) -> None:
    other = selected_project()
    submit_version(other)
    session = open_session(client, other, client_headers)
    assert send(client, other, session["id"], client_headers).status_code == 201

    read = client.get(
        f"{base(submitted)}/chat/sessions/{session['id']}/messages", headers=client_headers
    )
    written = send(client, submitted, session["id"], client_headers)

    assert (read.status_code, error_code(read)) == (404, "NOT_FOUND")
    assert (written.status_code, error_code(written)) == (404, "NOT_FOUND")
