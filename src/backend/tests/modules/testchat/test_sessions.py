"""T001: opening sessions on the latest version and listing them (User Story 1)."""

from uuid import UUID

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.modules.agents.models import Agent
from app.shared.db import session_scope
from tests.modules.testchat.conftest import SubmitVersion
from tests.modules.testchat.helpers import base, error_code, open_session


def test_a_session_opens_on_the_latest_version_with_no_messages(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)

    assert session["projectId"] == str(submitted)
    assert (session["versionNo"], session["status"]) == (1, "OPEN")
    assert (session["messageCount"], session["messageLimit"]) == (0, 50)


def test_sessions_are_listed_newest_first_with_their_version(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    submit_version: SubmitVersion,
) -> None:
    first = open_session(client, submitted, client_headers)
    changes = client.post(
        f"{base(submitted)}/request-changes", headers=client_headers, json={"feedback": "Fix it."}
    )
    assert changes.status_code == 200, changes.text
    submit_version(submitted, instructions="Answer politely from the bakery documents.")
    second = open_session(client, submitted, client_headers)

    response = client.get(f"{base(submitted)}/chat/sessions", headers=client_headers)

    assert response.status_code == 200, response.text
    listed = response.json()["data"]
    assert [s["id"] for s in listed] == [second["id"], first["id"]]
    assert [(s["versionNo"], s["status"]) for s in listed] == [(2, "OPEN"), (1, "CLOSED")]


def test_an_empty_session_list_is_valid(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    response = client.get(f"{base(submitted)}/chat/sessions", headers=client_headers)

    assert (response.status_code, response.json()["data"]) == (200, [])


def test_a_session_cannot_open_before_submission(
    client: TestClient, project: UUID, client_headers: dict[str, str]
) -> None:
    response = client.post(f"{base(project)}/chat/sessions", headers=client_headers)

    assert (response.status_code, error_code(response)) == (409, "PROJECT_INVALID_STATE")


def test_a_session_cannot_open_while_changes_are_requested(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    client.post(
        f"{base(submitted)}/request-changes", headers=client_headers, json={"feedback": "Fix it."}
    )

    response = client.post(f"{base(submitted)}/chat/sessions", headers=client_headers)

    assert (response.status_code, error_code(response)) == (409, "PROJECT_INVALID_STATE")


def test_a_submitted_project_without_a_version_reports_no_version(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    with session_scope() as db:
        agent = db.scalars(select(Agent).where(Agent.project_id == submitted)).one()
        agent.latest_version_no = 0

    response = client.post(f"{base(submitted)}/chat/sessions", headers=client_headers)

    assert (response.status_code, error_code(response)) == (404, "AGENT_NO_VERSION")
