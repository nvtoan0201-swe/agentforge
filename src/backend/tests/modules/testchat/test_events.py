"""T004: a new version and the end of the project close sessions; history stays readable
(User Story 3)."""

from uuid import UUID

from fastapi.testclient import TestClient

from app.modules.proposals.service import ProjectService
from app.shared.db import session_scope
from tests.modules.proposals.helpers import selected_project
from tests.modules.testchat.conftest import SubmitVersion
from tests.modules.testchat.helpers import base, open_session, send, session_row


def _request_changes(client: TestClient, project_id: UUID, headers: dict[str, str]) -> None:
    response = client.post(
        f"{base(project_id)}/request-changes", headers=headers, json={"feedback": "Fix it."}
    )
    assert response.status_code == 200, response.text


def test_a_new_version_closes_only_the_sessions_of_older_versions(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    submit_version: SubmitVersion,
) -> None:
    old = open_session(client, submitted, client_headers)
    assert send(client, submitted, old["id"], client_headers).status_code == 201
    _request_changes(client, submitted, client_headers)
    assert session_row(old["id"]).status == "OPEN"  # a revision request alone closes nothing

    submit_version(submitted, instructions="Answer politely from the bakery documents.")

    assert session_row(old["id"]).status == "CLOSED"
    current = open_session(client, submitted, client_headers)
    assert (current["versionNo"], current["status"]) == (2, "OPEN")
    history = client.get(
        f"{base(submitted)}/chat/sessions/{old['id']}/messages", headers=client_headers
    )
    assert [m["role"] for m in history.json()["data"]] == ["USER", "AGENT"]


def test_approval_closes_every_open_session_of_the_project_only(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    submit_version: SubmitVersion,
) -> None:
    other = selected_project()
    submit_version(other)
    other_session = open_session(client, other, client_headers)
    sessions = [open_session(client, submitted, client_headers) for _ in range(2)]

    response = client.post(f"{base(submitted)}/approve", headers=client_headers)

    assert response.status_code == 200, response.text
    assert [session_row(s["id"]).status for s in sessions] == ["CLOSED", "CLOSED"]
    assert session_row(other_session["id"]).status == "OPEN"


def test_cancellation_closes_every_open_session(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)
    assert send(client, submitted, session["id"], client_headers).status_code == 201

    with session_scope() as db:  # a submitted project is cancelled through a refund
        ProjectService().open_dispute(db, submitted)
    with session_scope() as db:
        ProjectService().resolve_dispute(db, submitted, "REFUND")

    assert session_row(session["id"]).status == "CLOSED"
    listed = client.get(f"{base(submitted)}/chat/sessions", headers=client_headers).json()["data"]
    assert [s["status"] for s in listed] == ["CLOSED"]
    history = client.get(
        f"{base(submitted)}/chat/sessions/{session['id']}/messages", headers=client_headers
    )
    assert len(history.json()["data"]) == 2
