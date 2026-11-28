"""T002 and T003: grounded answers, nothing stored on model errors, and the session limits
(User Stories 2 and 3)."""

from collections.abc import Callable
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.modules.accounts.service import STUB_CLIENT_ID
from app.modules.agents import service as agents_service
from app.modules.proposals.service import ProjectService
from app.modules.testchat.service import ChatService
from app.modules.wallet.service import WalletService
from app.shared.ai.fake import FAKE_NO_KNOWLEDGE_ANSWER, FakeChatModel
from app.shared.ai.protocol import ChatMessage, ChatResult, ResponseFormat
from app.shared.auth import CurrentUser
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.agents.helpers import action, create_document, skill
from tests.modules.testchat.conftest import SubmitVersion
from tests.modules.testchat.helpers import (
    base,
    error_code,
    open_session,
    send,
    session_row,
    set_message_count,
    stored_messages,
)

HOURS = "The bakery is open 7:00-19:00 every day."
HANDOFF = {
    "key": "complaint",
    "condition": "The user wants to complain.",
    "message": "A manager will contact you.",
}


class ModelWithHook(FakeChatModel):
    """The fake model that runs `hook` once before its first answer (a change made by another
    request while the model is answering)."""

    def __init__(self, hook: Callable[[], None]) -> None:
        self.hook: Callable[[], None] | None = hook

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        if self.hook is not None:
            hook, self.hook = self.hook, None
            hook()
        return super().complete(messages, response_format)


def _use_model(monkeypatch: pytest.MonkeyPatch, model: Any) -> None:
    monkeypatch.setattr(agents_service, "get_chat_model", lambda: model)


def _client_balance() -> int:
    with session_scope() as db:
        return WalletService().get_wallet(db, STUB_CLIENT_ID).balance_cents


@pytest.fixture
def grounded(project: UUID, submit_version: SubmitVersion) -> UUID:
    """A submitted agent with one document, a skill, a mock action and a handoff rule."""
    document = create_document(project_id=project, texts=[HOURS], file_name="hours.txt")
    submit_version(
        project,
        documentIds=[str(document.id)],
        apiActions=[action(key="check-slots", parameters=[])],
        handoffRules=[HANDOFF],
        skills=[skill(key="billing")],
    )
    return project


# ------------------------------------------------------------------ answers (T002)


def test_an_answer_cites_its_document_and_shows_skill_action_and_handoff(
    client: TestClient, grounded: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, grounded, client_headers)
    balance = _client_balance()
    question = "[skill:billing] [action:check-slots] [handoff:complaint] When are you open?"

    response = send(client, grounded, session["id"], client_headers, question)

    assert response.status_code == 201, response.text
    answer = response.json()["data"]
    assert (answer["role"], answer["skillKey"], answer["handoff"]) == ("AGENT", "billing", True)
    [citation] = answer["citations"]
    assert (citation["fileName"], citation["chunkIndex"], citation["excerpt"]) == (
        "hours.txt",
        0,
        HOURS,
    )
    assert answer["actions"] == [
        {"actionKey": "check-slots", "mockResponse": {"slots": ["09:00", "14:30"]}}
    ]
    assert _client_balance() == balance  # test chat never charges the client
    assert session_row(session["id"]).message_count == 1

    reloaded = client.get(
        f"{base(grounded)}/chat/sessions/{session['id']}/messages", headers=client_headers
    ).json()["data"]
    assert reloaded[1] == answer
    assert reloaded[0]["content"] == question


def test_messages_are_returned_in_chronological_order(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)
    for question in ("First question?", "Second question?"):
        assert send(client, submitted, session["id"], client_headers, question).status_code == 201

    response = client.get(
        f"{base(submitted)}/chat/sessions/{session['id']}/messages", headers=client_headers
    )

    data = response.json()["data"]
    assert [m["role"] for m in data] == ["USER", "AGENT", "USER", "AGENT"]
    assert [data[0]["content"], data[2]["content"]] == ["First question?", "Second question?"]
    assert data[0]["citations"] == data[0]["actions"] == []
    assert session_row(session["id"]).message_count == 2


def test_an_unanswerable_question_gets_a_grounded_no_answer(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)

    answer = send(client, submitted, session["id"], client_headers).json()["data"]

    assert (answer["content"], answer["citations"]) == (FAKE_NO_KNOWLEDGE_ANSWER, [])


def test_an_empty_history_is_valid(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)

    response = client.get(
        f"{base(submitted)}/chat/sessions/{session['id']}/messages", headers=client_headers
    )

    assert (response.status_code, response.json()["data"]) == (200, [])


@pytest.mark.parametrize(
    ("code", "status"), [("AI_PROVIDER_ERROR", 502), ("AI_PROVIDER_TIMEOUT", 504)]
)
def test_a_model_failure_stores_nothing(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
    code: str,
    status: int,
) -> None:
    session = open_session(client, submitted, client_headers)

    class Failing(FakeChatModel):
        def complete(
            self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
        ) -> ChatResult:
            raise AppError(code)

    _use_model(monkeypatch, Failing())

    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (status, code)
    assert stored_messages(session["id"]) == []
    assert session_row(session["id"]).message_count == 0


@pytest.mark.parametrize("content", ["", "x" * 2001])
def test_a_blank_or_overlong_question_is_rejected(
    client: TestClient, submitted: UUID, client_headers: dict[str, str], content: str
) -> None:
    session = open_session(client, submitted, client_headers)

    response = send(client, submitted, session["id"], client_headers, content)

    assert (response.status_code, error_code(response)) == (400, "VALIDATION_FAILED")
    assert session_row(session["id"]).message_count == 0


# ------------------------------------------------------------------ limits (T003)


def test_the_fiftieth_question_is_answered_and_the_next_is_rejected(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)
    set_message_count(session["id"], 49)

    assert send(client, submitted, session["id"], client_headers).status_code == 201
    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (409, "CHAT_MESSAGE_LIMIT")
    row = session_row(session["id"])
    assert (row.message_count, row.status) == (50, "OPEN")
    assert len(stored_messages(session["id"])) == 2
    assert open_session(client, submitted, client_headers)["messageCount"] == 0


def test_a_closed_session_rejects_questions(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)
    with session_scope() as db:
        ProjectService().approve(db, submitted)

    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (409, "CHAT_SESSION_CLOSED")
    assert stored_messages(session["id"]) == []


def test_sending_is_limited_to_twenty_questions_a_minute(
    client: TestClient, submitted: UUID, client_headers: dict[str, str]
) -> None:
    session = open_session(client, submitted, client_headers)
    for _ in range(20):
        assert send(client, submitted, session["id"], client_headers).status_code == 201

    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (429, "RATE_LIMITED")
    assert int(response.headers["Retry-After"]) >= 1
    assert session_row(session["id"]).message_count == 20


def test_an_answer_is_discarded_when_the_session_closes_during_inference(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = open_session(client, submitted, client_headers)

    def approve() -> None:
        with session_scope() as db:
            ProjectService().approve(db, submitted)

    _use_model(monkeypatch, ModelWithHook(approve))

    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (409, "CHAT_SESSION_CLOSED")
    assert stored_messages(session["id"]) == []
    assert session_row(session["id"]).message_count == 0


def test_two_questions_at_forty_nine_store_only_one_exchange(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    session = open_session(client, submitted, client_headers)
    set_message_count(session["id"], 49)
    client_user = CurrentUser(STUB_CLIENT_ID, "CLIENT")

    def other_request() -> None:
        ChatService().send(client_user, submitted, UUID(session["id"]), "The other question")

    _use_model(monkeypatch, ModelWithHook(other_request))

    response = send(client, submitted, session["id"], client_headers)

    assert (response.status_code, error_code(response)) == (409, "CHAT_MESSAGE_LIMIT")
    stored = stored_messages(session["id"])
    assert [m.content for m in stored if m.role == "USER"] == ["The other question"]
    assert session_row(session["id"]).message_count == 50


def test_no_transaction_is_open_while_the_model_answers(
    client: TestClient,
    submitted: UUID,
    client_headers: dict[str, str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Research R2: neither the auth dependency nor testchat keeps a transaction open."""
    session = open_session(client, submitted, client_headers)
    open_transactions: list[int] = []

    def count_open_transactions() -> None:
        with session_scope() as db:
            count = db.scalar(
                text(
                    "SELECT count(*) FROM pg_stat_activity WHERE datname = current_database() "
                    "AND state LIKE 'idle in transaction%' AND pid <> pg_backend_pid()"
                )
            )
            open_transactions.append(int(count or 0))

    _use_model(monkeypatch, ModelWithHook(count_open_transactions))

    assert send(client, submitted, session["id"], client_headers).status_code == 201
    assert open_transactions == [0]
