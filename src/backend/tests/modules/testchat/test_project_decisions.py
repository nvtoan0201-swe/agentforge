"""T005 and T006: approval releases the escrow once; change requests are limited to two and
store their feedback as a note in the same transaction (User Stories 4 and 5)."""

from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from httpx import Response
from sqlalchemy import select

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.agents.models import Agent, AgentVersion
from app.modules.testchat import repository as testchat_repository
from app.modules.wallet.models import Escrow
from app.shared.db import session_scope
from tests.modules.testchat.conftest import SubmitVersion
from tests.modules.testchat.helpers import base, error_code, note_contents
from tests.modules.wallet.helpers import balance_of, escrow_status, platform_balance

PRICE = 10000  # tests/modules/proposals/helpers.py BODY


def _money(project_id: UUID) -> tuple[int, int, int, str | None]:
    with session_scope() as db:
        return (
            balance_of(db, STUB_CLIENT_ID),
            balance_of(db, STUB_BUILDER_ID),
            platform_balance(db),
            escrow_status(db, project_id),
        )


def _version_statuses(project_id: UUID) -> list[str]:
    with session_scope() as db:
        return list(
            db.scalars(
                select(AgentVersion.status)
                .join(Agent, Agent.id == AgentVersion.agent_id)
                .where(Agent.project_id == project_id)
                .order_by(AgentVersion.version_no)
            )
        )


def _request_changes(
    client: TestClient, project_id: UUID, headers: dict[str, str], text: str
) -> Response:
    return client.post(
        f"{base(project_id)}/request-changes", headers=headers, json={"feedback": text}
    )


# ------------------------------------------------------------------ approve (T005)


def test_approval_releases_ninety_percent_to_the_builder_and_ten_to_the_platform(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    client_before, builder_before, platform_before, _ = _money(submitted)

    response = client.post(f"{base(submitted)}/approve", headers=client_headers)

    assert response.status_code == 200, response.text
    project = response.json()["data"]
    assert (project["id"], project["status"]) == (str(submitted), "APPROVED")
    assert project["approvedAt"] is not None
    assert _money(submitted) == (
        client_before,
        builder_before + PRICE * 90 // 100,
        platform_before + PRICE * 10 // 100,
        "RELEASED",
    )
    assert _version_statuses(submitted) == ["APPROVED"]


def test_a_repeated_approval_releases_nothing(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    assert client.post(f"{base(submitted)}/approve", headers=client_headers).status_code == 200
    money = _money(submitted)

    response = client.post(f"{base(submitted)}/approve", headers=client_headers)

    assert (response.status_code, error_code(response)) == (409, "PROJECT_INVALID_STATE")
    assert _money(submitted) == money


def test_approval_before_submission_is_rejected(
    client: TestClient, project: UUID, client_headers: dict[str, str]
) -> None:
    money = _money(project)

    response = client.post(f"{base(project)}/approve", headers=client_headers)

    assert (response.status_code, error_code(response)) == (409, "PROJECT_INVALID_STATE")
    assert _money(project) == money


def test_approval_without_a_held_escrow_is_rejected(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    with session_scope() as db:
        escrow = db.scalars(select(Escrow).where(Escrow.project_id == submitted)).one()
        escrow.status = "REFUNDED"
    money = _money(submitted)

    response = client.post(f"{base(submitted)}/approve", headers=client_headers)

    assert (response.status_code, error_code(response)) == (409, "ESCROW_NOT_HELD")
    assert _money(submitted) == money
    detail = client.get(base(submitted), headers=client_headers).json()["data"]
    assert detail["status"] == "SUBMITTED"


# ------------------------------------------------------------------ request changes (T006)


def test_two_change_requests_are_allowed_and_the_third_is_rejected(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    submit_version: SubmitVersion,
) -> None:
    first = _request_changes(client, submitted, client_headers, "Add the prices.")
    assert first.status_code == 200, first.text
    assert (first.json()["data"]["status"], first.json()["data"]["revisionsLeft"]) == (
        "REVISION_REQUESTED",
        1,
    )
    assert _version_statuses(submitted) == ["CHANGES_REQUESTED"]
    submit_version(submitted, instructions="Version two.")
    second = _request_changes(client, submitted, client_headers, "Be more polite.")
    assert second.json()["data"]["revisionsLeft"] == 0
    submit_version(submitted, instructions="Version three.")

    third = _request_changes(client, submitted, client_headers, "One more change.")

    assert (third.status_code, error_code(third)) == (409, "REVISION_LIMIT_REACHED")
    assert note_contents(submitted) == ["Add the prices.", "Be more polite."]
    assert _version_statuses(submitted) == ["CHANGES_REQUESTED", "CHANGES_REQUESTED", "SUBMITTED"]
    detail = client.get(base(submitted), headers=client_headers).json()["data"]
    assert (detail["status"], detail["revisionCount"]) == ("SUBMITTED", 2)


def test_the_feedback_note_is_written_by_the_client(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    _request_changes(client, submitted, client_headers, "Add the prices.")

    notes = client.get(f"{base(submitted)}/notes", headers=client_headers).json()["data"]

    assert [(n["content"], n["author"]["id"]) for n in notes] == [
        ("Add the prices.", str(STUB_CLIENT_ID))
    ]


@pytest.mark.parametrize("feedback", ["", "x" * 2001])
def test_invalid_feedback_changes_nothing(
    client: TestClient, submitted: UUID, client_headers: dict[str, str], feedback: str
) -> None:
    response = _request_changes(client, submitted, client_headers, feedback)

    assert (response.status_code, error_code(response)) == (400, "VALIDATION_FAILED")
    assert note_contents(submitted) == []
    assert _version_statuses(submitted) == ["SUBMITTED"]


def test_changes_cannot_be_requested_twice_on_one_version(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    _request_changes(client, submitted, client_headers, "Add the prices.")

    response = _request_changes(client, submitted, client_headers, "And the address.")

    assert (response.status_code, error_code(response)) == (409, "PROJECT_INVALID_STATE")
    assert note_contents(submitted) == ["Add the prices."]


def test_the_transition_is_rolled_back_when_the_note_cannot_be_stored(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def failing_insert(*_: object) -> None:
        raise RuntimeError("the note could not be stored")

    monkeypatch.setattr(testchat_repository, "insert_note", failing_insert)

    with pytest.raises(RuntimeError):
        _request_changes(client, submitted, client_headers, "Add the prices.")

    detail = client.get(base(submitted), headers=client_headers).json()["data"]
    assert (detail["status"], detail["revisionCount"]) == ("SUBMITTED", 0)
    assert _version_statuses(submitted) == ["SUBMITTED"]
