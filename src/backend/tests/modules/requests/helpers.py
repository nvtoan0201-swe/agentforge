"""Scenario rows for the `requests` tests.

Rows created through `create_request` are committed in a short-lived session, so a TestClient
request (which runs in its own transaction) can see them and no test session holds a lock while the
conftest truncates the tables between tests.
"""

from datetime import UTC, date, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.requests.models import Request
from app.shared.db import session_scope

DESCRIPTION = (
    "I run a bakery and need an assistant that answers customer questions from our documents."
)

BRIEF: dict[str, Any] = {
    "goal": "Answer common customer questions from the bakery's own documents.",
    "requiredDocuments": ["Price list", "Opening hours"],
    "sampleQuestions": ["What are your opening hours?", "How much is a birthday cake?"],
    "scope": "Answer questions about products, prices and opening hours.",
    "outOfScope": ["Accept payments"],
}

FOLLOW_UP: list[dict[str, Any]] = [
    {"question": "Who will use the agent?", "answer": None},
    {"question": "Which documents can it use?", "answer": None},
    {"question": "When should it hand over to a person?", "answer": None},
]


def future_deadline(days: int = 10) -> date:
    return datetime.now(UTC).date() + timedelta(days=days)


def complete_draft_values() -> dict[str, Any]:
    """The fields a DRAFT needs before it can be published."""
    return {
        "title": "Customer support assistant",
        "brief": {**BRIEF, "requiredDocuments": list(BRIEF["requiredDocuments"])},
        "budget_cents": 150_000,
        "deadline": future_deadline(),
    }


def build_request(
    *,
    client_id: UUID = STUB_CLIENT_ID,
    status: str = "DRAFT",
    title: str | None = None,
    description: str = DESCRIPTION,
    follow_up: list[dict[str, Any]] | None = None,
    brief: dict[str, Any] | None = None,
    budget_cents: int | None = None,
    deadline: date | None = None,
    published_at: datetime | None = None,
    assigned_builder_id: UUID | None = None,
) -> Request:
    complete = status in ("PUBLISHED", "ASSIGNED")
    return Request(
        id=uuid4(),
        client_id=client_id,
        title=title if title is not None else ("Customer support assistant" if complete else None),
        description=description,
        follow_up=[dict(item) for item in (follow_up if follow_up is not None else FOLLOW_UP)],
        brief=brief if brief is not None else (dict(BRIEF) if complete else None),
        budget_cents=budget_cents if budget_cents is not None else (150_000 if complete else None),
        deadline=deadline if deadline is not None else (future_deadline() if complete else None),
        status=status,
        assigned_builder_id=(
            (assigned_builder_id or STUB_BUILDER_ID) if status == "ASSIGNED" else None
        ),
        published_at=(
            published_at if published_at is not None else (datetime.now(UTC) if complete else None)
        ),
    )


def add_request(session: Session, **kwargs: Any) -> Request:
    """Add a row to the caller's transaction; the caller decides when to commit."""
    request = build_request(**kwargs)
    session.add(request)
    session.flush()
    return request


def create_request(**kwargs: Any) -> Request:
    """Create a committed row for an API test and return the detached object."""
    with session_scope() as session:
        request = add_request(session, **kwargs)
        session.flush()
    return request


def read_request(request_id: UUID) -> Request | None:
    with session_scope() as session:
        return session.get(Request, request_id)


def count_requests() -> int:
    with session_scope() as session:
        return session.scalar(select(func.count()).select_from(Request)) or 0
