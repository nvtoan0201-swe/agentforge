"""Service-level tests for `RequestService` (docs/analysis-and-design/modules.md, 5.2)."""

import threading
import time
from typing import Any

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.requests import repository
from app.modules.requests.models import Request
from app.modules.requests.schemas import AnswersInput, RequestCreate
from app.modules.requests.service import RequestService
from app.shared.ai import ChatMessage, ChatResult
from app.shared.ai.fake import FakeChatModel
from app.shared.ai.protocol import ResponseFormat
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.events import RequestCancelled, clear_subscribers, subscribe
from tests.modules.requests.helpers import (
    BRIEF,
    DESCRIPTION,
    add_request,
    complete_draft_values,
    create_request,
)


class _FixedModel:
    def __init__(self, data: dict[str, Any] | None) -> None:
        self._data = data

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        return ChatResult(content="{}", data=self._data)


class _FakeChatModel(FakeChatModel):
    """The shared fake, named locally so the tests read as a service double."""


def _request_count(db: Session) -> int:
    return db.scalar(select(func.count()).select_from(Request)) or 0


@pytest.mark.parametrize(
    "data",
    [
        None,
        {"questions": []},
        {"questions": ["only one"]},
        {"questions": ["one", "two", "three", "four"]},
        {"questions": ["ok", ""]},
        {"questions": ["ok", 2]},
        {"notQuestions": ["one", "two"]},
    ],
    ids=[
        "not-json-object",
        "none",
        "one",
        "four",
        "blank",
        "not-a-string",
        "wrong-key",
    ],
)
def test_create_request_validates_follow_up_output_before_inserting(
    db: Session, data: dict[str, Any] | None
) -> None:
    with pytest.raises(AppError) as error:
        RequestService().create_request(
            db,
            STUB_CLIENT_ID,
            RequestCreate(description=DESCRIPTION),
            chat_model=_FixedModel(data),
        )

    assert error.value.code == "AI_PROVIDER_ERROR"
    assert _request_count(db) == 0


@pytest.mark.parametrize(
    "data",
    [
        None,
        {"suggestedTitle": "A title"},
        {"suggestedTitle": "", "brief": BRIEF},
        {"suggestedTitle": "x" * 121, "brief": BRIEF},
        {"suggestedTitle": "A title", "brief": None},
        {"suggestedTitle": "A title", "brief": {**BRIEF, "goal": ""}},
        {"suggestedTitle": "A title", "brief": {**BRIEF, "sampleQuestions": []}},
        {
            "suggestedTitle": "A title",
            "brief": {key: value for key, value in BRIEF.items() if key != "scope"},
        },
    ],
    ids=[
        "not-json-object",
        "missing-brief",
        "blank-title",
        "long-title",
        "brief-not-object",
        "empty-goal",
        "no-sample-questions",
        "missing-scope",
    ],
)
def test_answer_questions_validates_brief_output_before_saving(
    db: Session, data: dict[str, Any] | None
) -> None:
    request = add_request(db, status="DRAFT")

    with pytest.raises(AppError) as error:
        RequestService().answer_questions(
            db,
            STUB_CLIENT_ID,
            request.id,
            AnswersInput(answers=["Customers", "Price list", "Legal questions"]),
            chat_model=_FixedModel(data),
        )

    assert error.value.code == "AI_PROVIDER_ERROR"
    db.refresh(request)
    assert request.brief is None
    assert request.title is None
    assert all(item["answer"] is None for item in request.follow_up)


def test_answer_questions_accepts_null_and_blank_answers_as_a_business_error(
    db: Session,
) -> None:
    request = add_request(db, status="DRAFT")

    for answers in (
        ["Customers", None, "Legal questions"],
        ["Customers", "   ", "Legal"],
    ):
        with pytest.raises(AppError) as error:
            RequestService().answer_questions(
                db,
                STUB_CLIENT_ID,
                request.id,
                AnswersInput(answers=answers),
            )
        assert error.value.code == "REQUEST_QUESTIONS_UNANSWERED"


def test_answer_questions_requires_exactly_one_answer_per_question(db: Session) -> None:
    request = add_request(db, status="DRAFT")

    with pytest.raises(AppError) as error:
        RequestService().answer_questions(
            db,
            STUB_CLIENT_ID,
            request.id,
            AnswersInput(answers=["Only one", "Only two"]),
        )

    assert error.value.code == "REQUEST_QUESTIONS_UNANSWERED"


def test_create_request_uses_the_fake_model_and_returns_a_draft(db: Session) -> None:
    result = RequestService().create_request(
        db,
        STUB_CLIENT_ID,
        RequestCreate(description=DESCRIPTION),
        chat_model=_FakeChatModel(),
    )

    assert result.status == "DRAFT"
    assert result.title is None
    assert result.brief is None
    assert result.proposal_count == 0
    assert 2 <= len(result.follow_up) <= 3
    assert all(item.answer is None for item in result.follow_up)
    assert result.client.id == STUB_CLIENT_ID


def test_get_request_returns_null_optional_fields_for_a_draft(db: Session) -> None:
    request = add_request(db, status="DRAFT")

    summary = RequestService().get_request(db, request.id)

    assert summary.id == request.id
    assert summary.client_id == STUB_CLIENT_ID
    assert summary.status == "DRAFT"
    assert summary.title is None
    assert summary.budget_cents is None
    assert summary.deadline is None
    assert summary.brief is None


def test_get_request_returns_not_found_for_an_unknown_id(db: Session) -> None:
    request = add_request(db, status="DRAFT")
    request_id = request.id
    db.delete(request)
    db.flush()

    with pytest.raises(AppError) as error:
        RequestService().get_request(db, request_id)

    assert error.value.code == "NOT_FOUND"


@pytest.mark.parametrize("status", ["DRAFT", "ASSIGNED", "CANCELLED"])
def test_require_published_rejects_every_other_status(db: Session, status: str) -> None:
    request = add_request(db, status=status)

    with pytest.raises(AppError) as error:
        RequestService().require_published(db, request.id)

    assert error.value.code == "REQUEST_NOT_PUBLISHED"


def test_require_published_returns_a_complete_summary(db: Session) -> None:
    request = add_request(db, status="PUBLISHED")

    summary = RequestService().require_published(db, request.id)

    assert summary.id == request.id
    assert summary.client_id == STUB_CLIENT_ID
    assert summary.title == "Customer support assistant"
    assert summary.budget_cents == 150_000
    assert summary.deadline is not None
    assert summary.brief.goal == BRIEF["goal"]
    assert summary.brief.scope == BRIEF["scope"]
    assert summary.brief.sample_questions == BRIEF["sampleQuestions"]


def test_mark_assigned_moves_published_to_assigned_once(db: Session) -> None:
    request = add_request(db, status="PUBLISHED")
    service = RequestService()

    service.mark_assigned(db, request.id, STUB_BUILDER_ID)
    db.refresh(request)
    assert request.status == "ASSIGNED"
    assert request.assigned_builder_id == STUB_BUILDER_ID

    with pytest.raises(AppError) as error:
        service.mark_assigned(db, request.id, STUB_BUILDER_ID)
    assert error.value.code == "REQUEST_NOT_PUBLISHED"


def test_add_and_remove_proposal_change_the_count(db: Session) -> None:
    request = add_request(db, status="PUBLISHED")
    service = RequestService()

    service.add_proposal(db, request.id)
    service.add_proposal(db, request.id)
    service.remove_proposal(db, request.id)

    db.refresh(request)
    assert request.proposal_count == 1


@pytest.mark.parametrize("status", ["DRAFT", "ASSIGNED", "CANCELLED"])
def test_proposal_count_changes_only_while_published(db: Session, status: str) -> None:
    request = add_request(db, status=status)

    with pytest.raises(AppError) as error:
        RequestService().add_proposal(db, request.id)

    assert error.value.code == "REQUEST_NOT_PUBLISHED"


def test_mark_assigned_rejects_an_unknown_request(db: Session) -> None:
    request = add_request(db, status="PUBLISHED")
    request_id = request.id
    db.delete(request)
    db.flush()

    with pytest.raises(AppError) as error:
        RequestService().mark_assigned(db, request_id, STUB_BUILDER_ID)

    assert error.value.code == "NOT_FOUND"


def test_require_published_returns_not_found_for_an_unknown_request(db: Session) -> None:
    request = add_request(db, status="PUBLISHED")
    request_id = request.id
    db.delete(request)
    db.flush()

    with pytest.raises(AppError) as error:
        RequestService().require_published(db, request_id)

    assert error.value.code == "NOT_FOUND"


def test_publish_and_cancel_are_serialized_and_publish_one_event(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    request = create_request(status="DRAFT", **complete_draft_values())
    request_id = request.id
    locked = threading.Event()
    release = threading.Event()
    events: list[RequestCancelled] = []
    errors: list[BaseException] = []
    original_save = repository.save_request

    def slow_save(session: Session, row: Request) -> Request:
        saved = original_save(session, row)
        if threading.current_thread().name == "publisher":
            locked.set()
            if not release.wait(timeout=5):
                raise TimeoutError("the test did not release the publisher")
        return saved

    def record_event(_: Session, event: RequestCancelled) -> None:
        events.append(event)

    def run_publish() -> None:
        try:
            with session_scope() as session:
                RequestService().publish_request(session, STUB_CLIENT_ID, request_id)
        except BaseException as exc:
            errors.append(exc)

    def run_cancel() -> None:
        try:
            with session_scope() as session:
                RequestService().cancel_request(session, STUB_CLIENT_ID, request_id)
        except BaseException as exc:
            errors.append(exc)

    monkeypatch.setattr(repository, "save_request", slow_save)
    subscribe(RequestCancelled, record_event)
    publisher = threading.Thread(target=run_publish, name="publisher")
    canceller = threading.Thread(target=run_cancel, name="canceller")
    try:
        publisher.start()
        assert locked.wait(timeout=5)
        canceller.start()
        time.sleep(0.2)  # give the canceller time to block on the row lock
        release.set()
        publisher.join(timeout=5)
        canceller.join(timeout=5)

        assert not publisher.is_alive()
        assert not canceller.is_alive()
        assert errors == []
        stored: Request | None
        with session_scope() as session:
            stored = session.get(Request, request_id)
        assert stored is not None
        assert stored.status == "CANCELLED"
        assert [event.request_id for event in events] == [request_id]

        # A further cancel must not publish a second event.
        with session_scope() as session, pytest.raises(AppError) as error:
            RequestService().cancel_request(session, STUB_CLIENT_ID, request_id)
        assert error.value.code == "REQUEST_NOT_EDITABLE"
        assert len(events) == 1
    finally:
        release.set()
        publisher.join(timeout=5)
        canceller.join(timeout=5)
        clear_subscribers()


class _RowLockProbeModel(FakeChatModel):
    """Checks, while the AI is "working", whether another transaction can lock the request row."""

    def __init__(self, request_id: Any) -> None:
        self._request_id = request_id
        self.row_was_free: bool | None = None

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        with session_scope() as other:
            locked = other.execute(
                text("SELECT id FROM requests WHERE id = :id FOR UPDATE NOWAIT"),
                {"id": self._request_id},
            )
            self.row_was_free = locked.first() is not None
        return super().complete(messages, response_format=response_format)


class _CancelDuringAiModel(FakeChatModel):
    """Cancels the draft in another transaction while the brief is being generated."""

    def __init__(self, request_id: Any) -> None:
        self._request_id = request_id

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        with session_scope() as other:
            RequestService().cancel_request(other, STUB_CLIENT_ID, self._request_id)
        return super().complete(messages, response_format=response_format)


def _answers() -> AnswersInput:
    return AnswersInput(answers=["Customers", "Our price list", "When they ask for a refund"])


def test_answer_questions_does_not_hold_the_row_lock_during_the_ai_call(db: Session) -> None:
    request = create_request(status="DRAFT")
    model = _RowLockProbeModel(request.id)

    with session_scope() as session:
        RequestService().answer_questions(
            session, STUB_CLIENT_ID, request.id, _answers(), chat_model=model
        )

    assert model.row_was_free is True


def test_answer_questions_discards_the_brief_when_the_draft_changed_during_the_ai_call(
    db: Session,
) -> None:
    request = create_request(status="DRAFT")

    with session_scope() as session, pytest.raises(AppError) as error:
        RequestService().answer_questions(
            session,
            STUB_CLIENT_ID,
            request.id,
            _answers(),
            chat_model=_CancelDuringAiModel(request.id),
        )

    assert error.value.code == "REQUEST_NOT_EDITABLE"
    with session_scope() as session:
        stored = session.get(Request, request.id)
        assert stored is not None
        assert stored.status == "CANCELLED"
        assert stored.brief is None


def test_keyword_search_uses_the_full_text_index(db: Session) -> None:
    add_request(db, status="PUBLISHED", title="Bakery assistant")
    db.execute(text("SET LOCAL enable_seqscan = off"))

    statement = select(Request.id).where(repository._matches_keywords("bakery"))
    compiled = statement.compile(db.get_bind())
    explained = db.connection().exec_driver_sql(f"EXPLAIN {compiled}", compiled.params)
    plan = [row[0] for row in explained]

    assert any("ix_requests_search" in line for line in plan), plan
