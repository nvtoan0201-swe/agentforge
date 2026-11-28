"""Concurrency of hosted answers (T035, research R2 and R3): two requests that both pass the first
checks, and changes made by another session while the model is answering."""

import threading
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

import pytest
from fastapi.testclient import TestClient

from app.modules.agents import service as agents_service
from app.modules.delivery.chat_service import VisitorChatService
from app.modules.proposals.service import ProjectService
from app.shared.ai.fake import FakeChatModel
from app.shared.ai.protocol import ChatMessage, ChatResult, ResponseFormat
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError
from tests.modules.delivery.chat_helpers import (
    QUESTION,
    client_balance,
    conversation,
    deployment,
    messages,
    start,
    update_conversation,
    update_deployment,
    usage_totals,
)

PRICE = 5


class BarrierModel(FakeChatModel):
    """Holds every answering thread until all of them have passed the first checks."""

    def __init__(self, parties: int) -> None:
        self.barrier = threading.Barrier(parties, timeout=20)

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.barrier.wait()
        return super().complete(messages, response_format)


class HookModel(FakeChatModel):
    """Runs `hook` (another session's change) before answering."""

    def __init__(self, hook: Callable[[], None]) -> None:
        self.hook = hook

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.hook()
        return super().complete(messages, response_format)


def _run_together(calls: list[Callable[[], Any]]) -> list[str]:
    """Runs the calls in parallel threads; returns "OK" or the error code of each."""
    results: list[str] = [""] * len(calls)

    def run(index: int) -> None:
        try:
            calls[index]()
            results[index] = "OK"
        except AppError as exc:
            results[index] = exc.code

    threads = [threading.Thread(target=run, args=(i,)) for i in range(len(calls))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(timeout=60)
    return results


def _ask(key: str, conversation_id: str, token: str) -> Callable[[], Any]:
    return lambda: VisitorChatService().send(key, UUID(conversation_id), token, QUESTION)


def _agent_rows(conversation_ids: list[str]) -> int:
    return sum(1 for cid in conversation_ids for m in messages(cid) if m.role == "AGENT")


def _assert_ledger_matches(conversation_ids: list[str]) -> None:
    """SC-001: charges = stored answers x price = platform usage revenue."""
    charged, revenue = usage_totals()
    assert charged == revenue == _agent_rows(conversation_ids) * PRICE


@pytest.fixture
def second_approved(submit_project: Callable[[], UUID]) -> UUID:
    project_id = submit_project()
    with session_scope() as db:
        ProjectService().approve(db, project_id)
    return project_id


def test_two_messages_with_one_answer_left_today_give_one_answer(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    today = datetime.now(UTC).date()
    update_deployment(approved, daily_message_limit=1, answers_today=0, usage_date=today)
    key = deployment(approved).public_key
    first = start(client, key)
    second = start(client, key)
    shared_model = BarrierModel(2)
    monkeypatch.setattr(agents_service, "get_chat_model", lambda: shared_model)

    results = _run_together([_ask(key, *first), _ask(key, *second)])

    assert sorted(results) == ["DEPLOYMENT_UNAVAILABLE", "OK"]
    assert deployment(approved).answers_today == 1
    assert deployment(approved).last_issue == "DAILY_LIMIT"
    _assert_ledger_matches([first[0], second[0]])


def test_two_messages_at_49_store_only_one(
    client: TestClient, approved: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    key = deployment(approved).public_key
    conversation_id, token = start(client, key)
    update_conversation(conversation_id, message_count=49)
    shared_model = BarrierModel(2)
    monkeypatch.setattr(agents_service, "get_chat_model", lambda: shared_model)

    results = _run_together([_ask(key, conversation_id, token), _ask(key, conversation_id, token)])

    assert sorted(results) == ["CONVERSATION_MESSAGE_LIMIT", "OK"]
    assert conversation(conversation_id).message_count == 50
    assert len(messages(conversation_id)) == 2
    _assert_ledger_matches([conversation_id])


def test_the_platform_limit_holds_across_two_agents(
    client: TestClient,
    approved: UUID,
    second_approved: UUID,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("HOSTED_GLOBAL_DAILY_LIMIT", "1")
    get_settings.cache_clear()
    first_key = deployment(approved).public_key
    second_key = deployment(second_approved).public_key
    first = start(client, first_key)
    second = start(client, second_key)
    shared_model = BarrierModel(2)
    monkeypatch.setattr(agents_service, "get_chat_model", lambda: shared_model)

    results = _run_together([_ask(first_key, *first), _ask(second_key, *second)])

    get_settings.cache_clear()
    assert sorted(results) == ["DEPLOYMENT_UNAVAILABLE", "OK"]
    _assert_ledger_matches([first[0], second[0]])


def _pause(project_id: UUID) -> Callable[[], None]:
    return lambda: update_deployment(project_id, status="PAUSED")


def _rotate(project_id: UUID) -> Callable[[], None]:
    return lambda: update_deployment(project_id, public_key="agt_" + "R" * 22)


def _remove_origin(project_id: UUID) -> Callable[[], None]:
    return lambda: update_deployment(project_id, allowed_origins=["https://other.example.com"])


@pytest.mark.parametrize(
    ("change", "code"),
    [
        (_pause, "DEPLOYMENT_UNAVAILABLE"),
        (_rotate, "DEPLOYMENT_NOT_FOUND"),
        (_remove_origin, "DEPLOYMENT_UNAVAILABLE"),
    ],
)
def test_changes_during_inference_discard_the_answer(
    client: TestClient,
    approved: UUID,
    monkeypatch: pytest.MonkeyPatch,
    change: Callable[[UUID], Callable[[], None]],
    code: str,
) -> None:
    update_deployment(approved, allowed_origins=["https://lansbakery.vn"])
    key = deployment(approved).public_key
    conversation_id, token = start(client, key, "WIDGET", "https://lansbakery.vn")
    row = deployment(approved)
    before = (
        client_balance(),
        usage_totals(),
        row.answers_today,
        row.total_answers,
        row.total_charged_cents,
    )
    monkeypatch.setattr(agents_service, "get_chat_model", lambda: HookModel(change(approved)))

    with pytest.raises(AppError) as error:
        _ask(key, conversation_id, token)()

    assert error.value.code == code
    row = deployment(approved)
    after = (
        client_balance(),
        usage_totals(),
        row.answers_today,
        row.total_answers,
        row.total_charged_cents,
    )
    assert after == before
    assert messages(conversation_id) == []
    assert conversation(conversation_id).message_count == 0
    assert row.last_issue is None
