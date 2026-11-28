"""Endpoint 9 of contracts/delivery-api.md (T034): the six checks in order, charging exactly once,
and nothing stored when an answer is refused or discarded."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.modules.agents import service as agents_service
from app.modules.proposals.service import ProjectService
from app.shared.ai.fake import FAKE_COMPLETION_TOKENS, FAKE_PROMPT_TOKENS, FakeChatModel
from app.shared.ai.protocol import ChatMessage, ChatResult, ResponseFormat
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.delivery.chat_helpers import (
    client_balance,
    conversation,
    deployment,
    error_code,
    messages,
    send,
    start,
    update_conversation,
    update_deployment,
    usage_totals,
)
from tests.modules.proposals.helpers import selected_project

PRICE = 5  # HOSTED_ANSWER_PRICE_CENTS default


@pytest.fixture
def approved_with(
    client: TestClient, auth_headers: Callable[..., dict[str, str]]
) -> Callable[[dict[str, Any]], UUID]:
    """An approved project whose agent uses the given configuration fields."""
    headers = auth_headers("BUILDER")

    def build(extra: dict[str, Any]) -> UUID:
        pid = selected_project()
        path = f"/api/v1/projects/{pid}/agent"
        config = {"name": "Bakery", "instructions": "Answer from the bakery documents.", **extra}
        saved = client.put(path + "/draft", headers=headers, json={"config": config})
        assert saved.status_code == 200, saved.text
        assert client.post(path + "/submit", headers=headers).status_code == 201
        with session_scope() as db:
            ProjectService().approve(db, pid)
        return pid

    return build


class ModelWithHook(FakeChatModel):
    """The fake model that runs `hook` once before its first answer (another session's change
    while the model is answering)."""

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


def _snapshot(project_id: UUID, conversation_id: str) -> tuple[Any, ...]:
    row = deployment(project_id)
    talk = conversation(conversation_id)
    return (
        client_balance(),
        usage_totals(),
        len(messages(conversation_id)),
        row.answers_today,
        row.total_answers,
        row.total_charged_cents,
        talk.message_count,
    )


# ------------------------------------------------------------------ success


def test_an_answer_is_charged_once_and_stored_with_its_tokens(
    client: TestClient, approved: UUID
) -> None:
    update_deployment(approved, last_issue="DAILY_LIMIT", last_issue_at=datetime.now(UTC))
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    balance = client_balance()

    response = send(client, key, conversation_id, token)

    assert response.status_code == 201, response.text
    body = response.json()["data"]
    assert (body["role"], body["handoff"], body["citations"]) == ("AGENT", False, [])
    assert client_balance() == balance - PRICE
    assert usage_totals() == (PRICE, PRICE)
    stored = messages(conversation_id)
    assert [m.role for m in stored] == ["USER", "AGENT"]
    agent = stored[1]
    assert (agent.charged_cents, agent.prompt_tokens, agent.completion_tokens) == (
        PRICE,
        FAKE_PROMPT_TOKENS,
        FAKE_COMPLETION_TOKENS,
    )
    assert stored[0].charged_cents is None
    row = deployment(approved)
    assert (row.answers_today, row.total_answers, row.total_charged_cents) == (1, 1, PRICE)
    assert (row.last_issue, row.last_issue_at) == (None, None)
    assert conversation(conversation_id).message_count == 1


def test_history_is_sent_back_to_the_model(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen: list[list[ChatMessage]] = []

    class Recording(FakeChatModel):
        def complete(
            self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
        ) -> ChatResult:
            seen.append(messages)
            return super().complete(messages, response_format)

    _use_model(monkeypatch, Recording())
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)

    send(client, key, conversation_id, token, "First question")
    send(client, key, conversation_id, token, "Second question")

    contents = [m.content for m in seen[-1]]
    assert "First question" in contents
    assert contents[-1] == "Second question"


# ------------------------------------------------------------------ the six checks


def test_the_checks_run_in_order_and_only_the_last_three_record_an_issue(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    update_deployment(approved, allowed_origins=["https://lansbakery.vn"])
    key = deployment(approved).public_key
    conversation_id, token = start(client, key, "WIDGET", "https://lansbakery.vn")
    today = datetime.now(UTC).date()
    monkeypatch.setenv("HOSTED_GLOBAL_DAILY_LIMIT", "1")
    monkeypatch.setenv("HOSTED_ANSWER_PRICE_CENTS", "100000000")
    get_settings.cache_clear()
    update_deployment(
        approved,
        status="PAUSED",
        allowed_origins=["https://other.example.com"],
        daily_message_limit=1,
        answers_today=1,
        usage_date=today,
    )
    update_conversation(conversation_id, message_count=50)
    expected = [
        ({"status": "ACTIVE"}, "DEPLOYMENT_UNAVAILABLE", None),
        ({"allowed_origins": []}, "CONVERSATION_MESSAGE_LIMIT", None),
        (None, "DEPLOYMENT_UNAVAILABLE", "DAILY_LIMIT"),
        ({"daily_message_limit": 2}, "DEPLOYMENT_UNAVAILABLE", "GLOBAL_LIMIT"),
        ("raise-global", "DEPLOYMENT_UNAVAILABLE", "OUT_OF_CREDIT"),
    ]
    first = send(client, key, conversation_id, token)
    assert (first.status_code, error_code(first)) == (409, "DEPLOYMENT_UNAVAILABLE")
    assert deployment(approved).last_issue is None
    for change, code, issue in expected:
        if change == "raise-global":
            monkeypatch.setenv("HOSTED_GLOBAL_DAILY_LIMIT", "1000")
            get_settings.cache_clear()
        elif change is None:
            update_conversation(conversation_id, message_count=0)
        else:
            update_deployment(approved, **change)  # type: ignore[arg-type]
        response = send(client, key, conversation_id, token)
        assert (response.status_code, error_code(response)) == (409, code)
        row = deployment(approved)
        assert row.last_issue == issue
        assert (row.last_issue_at is not None) == (issue is not None)
    get_settings.cache_clear()
    assert messages(conversation_id) == []
    assert usage_totals() == (0, 0)


def test_the_daily_counter_restarts_on_a_new_day(client: TestClient, approved: UUID) -> None:
    yesterday = datetime.now(UTC).date() - timedelta(days=1)
    update_deployment(approved, daily_message_limit=1, answers_today=1, usage_date=yesterday)
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)

    response = send(client, key, conversation_id, token)

    assert response.status_code == 201, response.text
    row = deployment(approved)
    assert (row.answers_today, row.usage_date) == (1, datetime.now(UTC).date())


# ------------------------------------------------------------------ handoff and live actions


def test_a_handoff_answer_marks_the_conversation(
    client: TestClient, approved_with: Callable[[dict[str, Any]], UUID]
) -> None:
    rule = {"key": "human", "condition": "A person is needed.", "message": "Lan will call you."}
    project_id = approved_with({"handoffRules": [rule]})
    key = deployment(project_id).public_key
    conversation_id, token = start(client, key)

    response = send(client, key, conversation_id, token, "[handoff:human] Custom cake?")

    assert response.status_code == 201, response.text
    assert (response.json()["data"]["content"], response.json()["data"]["handoff"]) == (
        "Lan will call you.",
        True,
    )
    assert conversation(conversation_id).handoff_requested is True


def test_live_actions_store_only_their_key_and_result_flag(
    client: TestClient,
    approved_with: Callable[[dict[str, Any]], UUID],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    action = {
        "key": "check-order",
        "name": "Check order",
        "description": "Order status",
        "method": "GET",
        "url": "https://api.example.test/orders",
        "parameters": [],
        "mockResponse": {"status": "mock"},
    }
    calls: list[str] = []

    def fake_call_action(method: str, url: str, parameters: dict[str, Any]) -> Any:
        calls.append(url)
        return {"status": "ready", "secret": "private order details"}

    monkeypatch.setattr(agents_service, "call_action", fake_call_action)
    project_id = approved_with({"apiActions": [action]})
    key = deployment(project_id).public_key
    conversation_id, token = start(client, key)

    response = send(client, key, conversation_id, token, "[action:check-order] Is it ready?")

    assert response.status_code == 201, response.text
    assert calls == ["https://api.example.test/orders"]
    agent = messages(conversation_id)[1]
    assert agent.actions == [{"actionKey": "check-order", "ok": True}]
    assert "private order details" not in str(agent.actions)
    assert "actions" not in response.json()["data"]


# ------------------------------------------------------------------ nothing stored


def test_an_ai_failure_stores_and_charges_nothing(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Failing(FakeChatModel):
        def complete(
            self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
        ) -> ChatResult:
            raise AppError("AI_PROVIDER_ERROR")

    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    before = _snapshot(approved, conversation_id)
    _use_model(monkeypatch, Failing())

    response = send(client, key, conversation_id, token)

    assert (response.status_code, error_code(response)) == (502, "AI_PROVIDER_ERROR")
    assert _snapshot(approved, conversation_id) == before


def test_a_wallet_drained_during_inference_discards_the_answer(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    before = _snapshot(approved, conversation_id)

    def drain() -> None:
        with session_scope() as db:
            db.execute(text("UPDATE wallets SET balance_cents = 0 WHERE kind = 'USER'"))

    _use_model(monkeypatch, ModelWithHook(drain))

    response = send(client, key, conversation_id, token)

    assert (response.status_code, error_code(response)) == (409, "DEPLOYMENT_UNAVAILABLE")
    after = _snapshot(approved, conversation_id)
    assert after[1:] == before[1:]  # ledger, messages and counters unchanged
    assert deployment(approved).last_issue == "OUT_OF_CREDIT"


# ------------------------------------------------------------------ input and rate limits


@pytest.mark.parametrize("content", ["", "x" * 2001])
def test_invalid_questions_are_refused(client: TestClient, approved: UUID, content: str) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)

    response = send(client, key, conversation_id, token, content)

    assert (response.status_code, error_code(response)) == (400, "VALIDATION_FAILED")
    assert messages(conversation_id) == []


def test_the_11th_message_per_minute_in_one_conversation_is_rate_limited(
    client: TestClient, approved: UUID
) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)

    responses = [send(client, key, conversation_id, token) for _ in range(11)]

    assert [r.status_code for r in responses[:10]] == [201] * 10
    assert (responses[10].status_code, error_code(responses[10])) == (429, "RATE_LIMITED")
