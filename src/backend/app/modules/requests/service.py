"""Public interface and business rules of `requests` (modules.md, Section 5.2).

The module owns the `requests` table and calls the AI only through `shared.ai.ChatModel`. It never
imports `proposals`; cancellation is announced with the `RequestCancelled` domain event, and
`proposals` keeps the proposal count and the assigned builder through `RequestService`.
"""

import logging
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import Any, cast
from uuid import UUID

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.modules.accounts.service import UserService, UserSummary
from app.modules.requests import prompts, repository
from app.modules.requests.errors import (
    REQUEST_INCOMPLETE,
    REQUEST_NOT_EDITABLE,
    REQUEST_NOT_PUBLISHED,
    REQUEST_QUESTIONS_UNANSWERED,
)
from app.modules.requests.models import Request as RequestRow
from app.modules.requests.schemas import (
    AnswersInput,
    BriefSchema,
    FollowUpItem,
    RequestCreate,
    RequestOut,
    RequestSort,
    RequestStatus,
    RequestUpdate,
    UserSummaryOut,
)
from app.shared.ai import ChatModel, get_chat_model
from app.shared.auth import CurrentUser
from app.shared.errors import AppError, ErrorDetail
from app.shared.events import RequestCancelled, publish
from app.shared.pagination import Page, PageParams

logger = logging.getLogger(__name__)

DRAFT = "DRAFT"
PUBLISHED = "PUBLISHED"
ASSIGNED = "ASSIGNED"
CANCELLED = "CANCELLED"

UNKNOWN_CLIENT_NAME = "Unknown client"


@dataclass(frozen=True)
class Brief:
    goal: str
    scope: str
    required_documents: list[str] = field(default_factory=list)
    sample_questions: list[str] = field(default_factory=list)
    out_of_scope: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class RequestSummary:
    id: UUID
    client_id: UUID
    status: RequestStatus
    title: str | None
    budget_cents: int | None
    deadline: date | None
    brief: Brief | None


@dataclass(frozen=True)
class PublishedRequestSummary:
    id: UUID
    client_id: UUID
    title: str
    budget_cents: int
    deadline: date
    brief: Brief


class RequestService:
    def get_request(self, db: Session, request_id: UUID) -> RequestSummary:
        row = repository.get_request(db, request_id)
        if row is None:
            raise AppError("NOT_FOUND")
        return _summary(row)

    def require_published(self, db: Session, request_id: UUID) -> PublishedRequestSummary:
        row = _published(db, request_id, lock=True)
        if (
            row.title is None
            or row.budget_cents is None
            or row.deadline is None
            or row.brief is None
        ):
            raise AppError("INTERNAL_ERROR")
        return PublishedRequestSummary(
            id=row.id,
            client_id=row.client_id,
            title=row.title,
            budget_cents=row.budget_cents,
            deadline=row.deadline,
            brief=_brief_from_json(row.brief),
        )

    def mark_assigned(self, db: Session, request_id: UUID, builder_id: UUID) -> None:
        """Move a published request to ASSIGNED inside the caller's transaction (feature 005).

        The caller already holds the row lock from `require_published`, so it is not taken again."""
        row = _published(db, request_id, lock=False)
        row.status = ASSIGNED
        row.assigned_builder_id = builder_id
        repository.save_request(db, row)

    def add_proposal(self, db: Session, request_id: UUID) -> None:
        """Count a new proposal of a published request (feature 005)."""
        _change_proposal_count(db, request_id, 1)

    def remove_proposal(self, db: Session, request_id: UUID) -> None:
        """Stop counting a withdrawn proposal of a published request (feature 005)."""
        _change_proposal_count(db, request_id, -1)

    def create_request(
        self,
        db: Session,
        client_id: UUID,
        body: RequestCreate,
        chat_model: ChatModel | None = None,
    ) -> RequestOut:
        questions = _generate_questions(_model(chat_model), body.description)
        row = RequestRow(
            client_id=client_id,
            description=body.description,
            follow_up=[{"question": question, "answer": None} for question in questions],
            status=DRAFT,
        )
        repository.add_request(db, row)
        return _to_out(row, UserService().get_user(db, client_id))

    def answer_questions(
        self,
        db: Session,
        client_id: UUID,
        request_id: UUID,
        body: AnswersInput,
        chat_model: ChatModel | None = None,
    ) -> RequestOut:
        # The AI call can take up to 30 s, so it runs before the row is locked; the draft is
        # locked and checked again only to write the result.
        row = _require_owned_draft(db, request_id, client_id, for_update=False)
        items = _follow_up(row)
        answers = [answer.strip() if answer is not None else "" for answer in body.answers]
        if len(answers) != len(items) or any(not answer for answer in answers):
            raise AppError(
                REQUEST_QUESTIONS_UNANSWERED,
                status=409,
                message="Answer every follow-up question before generating the brief.",
            )

        title, brief = _generate_brief(
            _model(chat_model),
            row.description,
            [item.question for item in items],
            answers,
        )
        row = _require_owned_draft(db, request_id, client_id)
        row.follow_up = [
            {"question": item.question, "answer": answer}
            for item, answer in zip(items, answers, strict=True)
        ]
        row.brief = brief.model_dump(by_alias=True)
        if not row.title or not row.title.strip():
            row.title = title
        repository.save_request(db, row)
        return _to_out(row, UserService().get_user(db, row.client_id))

    def update_request(
        self,
        db: Session,
        client_id: UUID,
        request_id: UUID,
        body: RequestUpdate,
    ) -> RequestOut:
        row = _require_owned_draft(db, request_id, client_id)
        if body.deadline is not None and body.deadline < _tomorrow_utc():
            raise AppError(
                "VALIDATION_FAILED",
                details=[ErrorDetail("deadline", "must be at least tomorrow (UTC)")],
            )
        fields = body.model_fields_set
        if "title" in fields:
            row.title = body.title
        if body.brief is not None:
            row.brief = body.brief.model_dump(by_alias=True)
        if "budget_cents" in fields:
            row.budget_cents = body.budget_cents
        if "deadline" in fields:
            row.deadline = body.deadline
        repository.save_request(db, row)
        return _to_out(row, UserService().get_user(db, row.client_id))

    def publish_request(self, db: Session, client_id: UUID, request_id: UUID) -> RequestOut:
        row = _require_owned_draft(db, request_id, client_id)
        if not _is_complete(row):
            raise AppError(
                REQUEST_INCOMPLETE,
                status=409,
                message="Add a title, a complete brief, a budget and a future deadline first.",
            )
        row.status = PUBLISHED
        row.published_at = datetime.now(UTC)
        repository.save_request(db, row)
        return _to_out(row, UserService().get_user(db, row.client_id))

    def cancel_request(self, db: Session, client_id: UUID, request_id: UUID) -> RequestOut:
        row = _require_owned(db, request_id, client_id)
        if row.status not in (DRAFT, PUBLISHED):
            raise AppError(
                REQUEST_NOT_EDITABLE,
                status=409,
                message="Only a draft or published request can be cancelled.",
            )
        row.status = CANCELLED
        repository.save_request(db, row)
        publish(db, RequestCancelled(request_id=row.id))
        return _to_out(row, UserService().get_user(db, row.client_id))

    def get_request_detail(self, db: Session, viewer: CurrentUser, request_id: UUID) -> RequestOut:
        row = repository.get_request(db, request_id)
        if row is None or not _can_view(viewer, row):
            raise AppError("NOT_FOUND")
        return _to_out(row, UserService().get_user(db, row.client_id))

    def list_requests(
        self,
        db: Session,
        viewer: CurrentUser,
        *,
        status: RequestStatus | None,
        query: str | None,
        min_budget_cents: int | None,
        max_budget_cents: int | None,
        deadline_before: date | None,
        sort: RequestSort,
        page: PageParams,
    ) -> Page[RequestOut]:
        if (
            min_budget_cents is not None
            and max_budget_cents is not None
            and min_budget_cents > max_budget_cents
        ):
            raise AppError(
                "VALIDATION_FAILED",
                details=[
                    ErrorDetail(
                        "minBudgetCents",
                        "must be less than or equal to maxBudgetCents",
                    )
                ],
            )

        only_published = viewer.role == "BUILDER"
        if only_published and status not in (None, PUBLISHED):
            return Page[RequestOut].build([], 0, page)

        rows, total = repository.list_requests(
            db,
            client_id=viewer.id if viewer.role == "CLIENT" else None,
            only_published=only_published,
            status=status,
            query=query,
            min_budget_cents=min_budget_cents,
            max_budget_cents=max_budget_cents,
            deadline_before=deadline_before,
            sort=sort,
            offset=page.offset,
            limit=page.page_size,
        )
        users = UserService().get_users(db, list(dict.fromkeys(row.client_id for row in rows)))
        items = [_to_out(row, users.get(row.client_id) or _unknown_client(row)) for row in rows]
        return Page[RequestOut].build(items, total, page)


def _model(chat_model: ChatModel | None) -> ChatModel:
    return chat_model or get_chat_model()


def _generate_questions(chat_model: ChatModel, description: str) -> list[str]:
    result = chat_model.complete(prompts.follow_up_messages(description), response_format="json")
    data = result.data
    if not isinstance(data, dict):
        raise _ai_error()
    raw_questions = data.get("questions")
    if not isinstance(raw_questions, list) or not 2 <= len(raw_questions) <= 3:
        raise _ai_error()

    questions: list[str] = []
    for raw_question in raw_questions:
        if not isinstance(raw_question, str):
            raise _ai_error()
        question = raw_question.strip()
        if not question:
            raise _ai_error()
        questions.append(question)
    return questions


def _generate_brief(
    chat_model: ChatModel,
    description: str,
    questions: list[str],
    answers: list[str],
) -> tuple[str, BriefSchema]:
    result = chat_model.complete(
        prompts.brief_messages(description, questions, answers), response_format="json"
    )
    data = result.data
    if not isinstance(data, dict):
        raise _ai_error()
    raw_title = data.get("suggestedTitle")
    if not isinstance(raw_title, str):
        raise _ai_error()
    title = raw_title.strip()
    if not 1 <= len(title) <= 120:
        raise _ai_error()
    raw_brief = data.get("brief")
    if not isinstance(raw_brief, dict):
        raise _ai_error()
    try:
        brief = BriefSchema.model_validate(raw_brief)
    except ValidationError as exc:
        raise _ai_error() from exc
    return title, brief


def _ai_error() -> AppError:
    return AppError("AI_PROVIDER_ERROR")


def _published(db: Session, request_id: UUID, *, lock: bool) -> RequestRow:
    row = repository.get_request(db, request_id, for_update=lock)
    if row is None:
        raise AppError("NOT_FOUND")
    if row.status != PUBLISHED:
        raise _not_published()
    return row


def _change_proposal_count(db: Session, request_id: UUID, delta: int) -> None:
    row = _published(db, request_id, lock=True)
    row.proposal_count += delta
    repository.save_request(db, row)


def _not_published() -> AppError:
    return AppError(
        REQUEST_NOT_PUBLISHED,
        status=409,
        message="The request is not open for proposals.",
    )


def _require_owned(
    db: Session, request_id: UUID, client_id: UUID, *, for_update: bool = True
) -> RequestRow:
    row = repository.get_request(db, request_id, for_update=for_update)
    if row is None or row.client_id != client_id:
        raise AppError("NOT_FOUND")
    return row


def _require_owned_draft(
    db: Session, request_id: UUID, client_id: UUID, *, for_update: bool = True
) -> RequestRow:
    row = _require_owned(db, request_id, client_id, for_update=for_update)
    if row.status != DRAFT:
        raise AppError(
            REQUEST_NOT_EDITABLE,
            status=409,
            message="Only draft requests can be edited.",
        )
    return row


def _follow_up(row: RequestRow) -> list[FollowUpItem]:
    try:
        return [FollowUpItem.model_validate(item) for item in row.follow_up]
    except ValidationError as exc:
        raise AppError("INTERNAL_ERROR") from exc


def _brief_from_json(value: dict[str, Any]) -> Brief:
    try:
        brief = BriefSchema.model_validate(value)
    except ValidationError as exc:
        raise AppError("INTERNAL_ERROR") from exc
    return Brief(
        goal=brief.goal,
        scope=brief.scope,
        required_documents=brief.required_documents,
        sample_questions=brief.sample_questions,
        out_of_scope=brief.out_of_scope,
    )


def _summary(row: RequestRow) -> RequestSummary:
    return RequestSummary(
        id=row.id,
        client_id=row.client_id,
        status=cast(RequestStatus, row.status),
        title=row.title,
        budget_cents=row.budget_cents,
        deadline=row.deadline,
        brief=_brief_from_json(row.brief) if row.brief is not None else None,
    )


def _unknown_client(row: RequestRow) -> UserSummary:
    """Owner placeholder when `accounts` no longer knows the client, so one row cannot break a
    whole list."""
    logger.warning("Request %s has an unknown client %s", row.id, row.client_id)
    return UserSummary(row.client_id, UNKNOWN_CLIENT_NAME, "CLIENT", "ACTIVE")


def _to_out(row: RequestRow, client: UserSummary) -> RequestOut:
    return RequestOut(
        id=row.id,
        client=UserSummaryOut(
            id=client.id,
            display_name=client.display_name,
            role=client.role,
        ),
        title=row.title,
        description=row.description,
        follow_up=_follow_up(row),
        brief=BriefSchema.model_validate(row.brief) if row.brief is not None else None,
        budget_cents=row.budget_cents,
        deadline=row.deadline,
        status=cast(RequestStatus, row.status),
        proposal_count=row.proposal_count,
        published_at=row.published_at,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


def _can_view(viewer: CurrentUser, row: RequestRow) -> bool:
    if viewer.role == "ADMIN":
        return True
    if viewer.role == "CLIENT":
        return row.client_id == viewer.id
    return row.status == PUBLISHED or row.assigned_builder_id == viewer.id


def _is_complete(row: RequestRow) -> bool:
    if not row.title or not row.title.strip():
        return False
    if row.budget_cents is None or row.budget_cents <= 0:
        return False
    if row.deadline is None or row.deadline < _tomorrow_utc():
        return False
    if row.brief is None:
        return False
    try:
        BriefSchema.model_validate(row.brief)
    except ValidationError:
        return False
    return True


def _tomorrow_utc() -> date:
    return datetime.now(UTC).date() + timedelta(days=1)
