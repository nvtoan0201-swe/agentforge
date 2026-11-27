"""`AgentRuntime` in LIVE mode (feature 009, research R2 and R5): live actions through
`shared/net.py`, token counts, and no database transaction open during model or action calls."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.agents import service
from app.modules.agents.models import Agent, AgentVersion
from app.modules.agents.service import ActionUse, AgentRuntime, Citation, KnowledgeService
from app.shared.ai.fake import (
    FAKE_COMPLETION_TOKENS,
    FAKE_PROMPT_TOKENS,
    FakeChatModel,
    FakeEmbedder,
)
from app.shared.ai.protocol import ChatMessage, ChatResult, ResponseFormat
from app.shared.db import get_engine
from app.shared.net import ActionCallError
from tests.modules.agents.helpers import CONTENT, action, config, create_document


def _committed_version(db: Session, data: dict[str, Any]) -> UUID:
    """A submitted version committed to the database, so that the short sessions of LIVE mode
    can read it."""
    agent = Agent(project_id=uuid4(), draft_config=data, latest_version_no=1)
    db.add(agent)
    db.flush()
    version = AgentVersion(
        agent_id=agent.id,
        version_no=1,
        config=data,
        status="APPROVED",
        submitted_at=datetime.now(UTC),
    )
    db.add(version)
    db.commit()
    return version.id


class TransactionWatch:
    """Records how many pooled connections are checked out at each model and action call."""

    def __init__(self) -> None:
        self.baseline = get_engine().pool.checkedout()  # type: ignore[attr-defined]
        self.seen: list[int] = []

    def check(self) -> None:
        self.seen.append(get_engine().pool.checkedout())  # type: ignore[attr-defined]


class WatchedModel(FakeChatModel):
    def __init__(self, watch: TransactionWatch) -> None:
        self.watch = watch

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.watch.check()
        return super().complete(messages, response_format)


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, str, dict[str, Any]]]:
    recorded: list[tuple[str, str, dict[str, Any]]] = []

    def fake_call_action(method: str, url: str, parameters: dict[str, Any]) -> Any:
        recorded.append((method, url, parameters))
        return {"slots": ["10:00"]}

    monkeypatch.setattr(service, "call_action", fake_call_action)
    return recorded


QUESTION = "[action:check-slots] Free slots?"


def test_live_actions_call_the_configured_url_and_report_tokens(
    db: Session, calls: list[tuple[str, str, dict[str, Any]]]
) -> None:
    version_id = _committed_version(db, config(apiActions=[action(parameters=[])]))
    runtime = AgentRuntime(FakeChatModel(), KnowledgeService(FakeEmbedder()))

    answer = runtime.answer(None, version_id, [], QUESTION, "LIVE")

    assert calls == [("GET", "https://api.example-clinic.com/slots", {})]
    assert answer.actions == [ActionUse("check-slots", {"slots": ["10:00"]}, ok=True)]
    # no skills: the action step and the final step
    assert (answer.prompt_tokens, answer.completion_tokens) == (
        2 * FAKE_PROMPT_TOKENS,
        2 * FAKE_COMPLETION_TOKENS,
    )


def test_a_failed_live_action_is_reported_to_the_model_as_unavailable(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    def refuse(method: str, url: str, parameters: dict[str, Any]) -> Any:
        raise ActionCallError("the action URL must point only to public addresses")

    monkeypatch.setattr(service, "call_action", refuse)
    seen: list[list[ChatMessage]] = []

    class RecordingModel(FakeChatModel):
        def complete(
            self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
        ) -> ChatResult:
            seen.append(messages)
            return super().complete(messages, response_format)

    version_id = _committed_version(db, config(apiActions=[action(parameters=[])]))

    answer = AgentRuntime(RecordingModel(), KnowledgeService(FakeEmbedder())).answer(
        None, version_id, [], QUESTION, "LIVE"
    )

    assert answer.actions == [ActionUse("check-slots", {"error": "unavailable"}, ok=False)]
    assert '{"error": "unavailable"}' in seen[-1][-1].content


def test_no_transaction_is_open_during_model_and_action_calls(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    document = create_document(project_id=uuid4())
    data = config(documentIds=[str(document.id)], apiActions=[action(parameters=[])])
    version_id = _committed_version(db, data)
    watch = TransactionWatch()

    def watched_call_action(method: str, url: str, parameters: dict[str, Any]) -> Any:
        watch.check()
        return {"slots": ["10:00"]}

    monkeypatch.setattr(service, "call_action", watched_call_action)

    answer = AgentRuntime(WatchedModel(watch), KnowledgeService(FakeEmbedder())).answer(
        None, version_id, [], QUESTION, "LIVE"
    )

    assert len(watch.seen) == 3  # answer step, action, final step
    assert watch.seen == [watch.baseline] * 3
    assert answer.citations == [Citation(document.id, document.file_name, 0, CONTENT.decode())]


def test_test_mode_still_returns_mock_responses_without_a_call(
    db: Session, calls: list[tuple[str, str, dict[str, Any]]]
) -> None:
    version_id = _committed_version(db, config(apiActions=[action(parameters=[])]))
    runtime = AgentRuntime(FakeChatModel(), KnowledgeService(FakeEmbedder()))

    answer = runtime.answer(db, version_id, [], QUESTION, "TEST")

    assert calls == []
    assert answer.actions == [ActionUse("check-slots", {"slots": ["09:00", "14:30"]}, ok=True)]
    assert answer.prompt_tokens == 2 * FAKE_PROMPT_TOKENS
