"""Public interface of `requests` (modules.md, Section 5.2).

STUB - replaced by feature 003. Every request ID returns the same fixed published request.
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_CLIENT_ID
from app.modules.requests.errors import REQUEST_NOT_PUBLISHED
from app.shared.errors import AppError

RequestStatus = Literal["DRAFT", "PUBLISHED", "ASSIGNED", "CANCELLED"]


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
        return RequestSummary(
            id=request_id,
            client_id=STUB_CLIENT_ID,
            title="Clinic booking assistant",
            budget_cents=150_000,
            deadline=date(2026, 12, 31),
            status="PUBLISHED",
            brief=Brief(
                goal="Answer patient questions and book appointments.",
                scope="Opening hours, prices and appointment booking.",
                required_documents=["Price list", "Opening hours"],
                sample_questions=["When are you open?"],
                out_of_scope=["Medical advice"],
            ),
        )

    def require_published(self, db: Session, request_id: UUID) -> PublishedRequestSummary:
        request = self.get_request(db, request_id)
        if request.status != "PUBLISHED":
            raise AppError(
                REQUEST_NOT_PUBLISHED, status=409, message="The request is not open for proposals."
            )
        if request.title is None or request.budget_cents is None or request.deadline is None:
            raise AppError("INTERNAL_ERROR")
        if request.brief is None:
            raise AppError("INTERNAL_ERROR")
        return PublishedRequestSummary(
            id=request.id,
            client_id=request.client_id,
            title=request.title,
            budget_cents=request.budget_cents,
            deadline=request.deadline,
            brief=request.brief,
        )

    def mark_assigned(self, db: Session, request_id: UUID) -> None:
        self.require_published(db, request_id)
