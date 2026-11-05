"""Seed data of `requests` (data-model.md, Section 6).

IDs are deterministic UUIDv5 values because the `proposals` seed refers to the two published
requests: `uuid5(NAMESPACE_URL, "agentforge:request:<key>")`.
"""

from collections.abc import Mapping
from datetime import UTC, date, datetime, timedelta
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_CLIENT_ID, STUB_CLIENT_OTHER_ID
from app.modules.requests.models import Request

REQUEST_CLIENT1_DRAFT_ID = uuid5(NAMESPACE_URL, "agentforge:request:client1-draft")
REQUEST_CLIENT1_PUBLISHED_ID = uuid5(NAMESPACE_URL, "agentforge:request:client1-published")
REQUEST_CLIENT2_PUBLISHED_ID = uuid5(NAMESPACE_URL, "agentforge:request:client2-published")

_DRAFT_DESCRIPTION = (
    "I run a small bakery and want an assistant that answers questions about our cakes, "
    "opening hours and delivery. I do not know which details the agent needs to do this well."
)

_PUBLISHED_A_TITLE = "Customer support assistant for the bakery"
_PUBLISHED_A_DESCRIPTION = (
    "We need an assistant on our website that answers common questions from customers about "
    "opening hours, cake prices and delivery zones, using our own documents."
)
_PUBLISHED_A_BRIEF = {
    "goal": "Answer common customer questions for a small bakery from the owners' documents.",
    "requiredDocuments": ["Price list", "Opening hours", "Delivery zones"],
    "sampleQuestions": [
        "What are your opening hours?",
        "How much does a birthday cake cost?",
        "Do you deliver to my neighbourhood?",
    ],
    "scope": "Answer questions about products, prices, opening hours and delivery zones.",
    "outOfScope": ["Accept payments", "Give medical or legal advice"],
}

_PUBLISHED_B_TITLE = "Appointment booking assistant for a dental clinic"
_PUBLISHED_B_DESCRIPTION = (
    "Our dental clinic receives the same questions about appointment times, insurance and "
    "preparation before a visit. We want an assistant that answers them from our documents."
)
_PUBLISHED_B_BRIEF = {
    "goal": "Answer patient questions about appointments and preparation from clinic documents.",
    "requiredDocuments": ["Appointment policy", "Insurance guide", "Visit checklist"],
    "sampleQuestions": [
        "How do I book an appointment?",
        "Which insurance plans do you accept?",
        "What should I bring to my first visit?",
    ],
    "scope": "Answer questions about booking, insurance and preparing for a visit.",
    "outOfScope": ["Diagnose a patient", "Change an existing appointment"],
}


def seed(db: Session) -> None:
    """Create the module's seed rows. Must be idempotent."""
    _add_if_missing(db, _draft_request())
    _add_if_missing(
        db,
        _published_request(
            REQUEST_CLIENT1_PUBLISHED_ID,
            STUB_CLIENT_ID,
            _PUBLISHED_A_TITLE,
            _PUBLISHED_A_DESCRIPTION,
            _PUBLISHED_A_BRIEF,
        ),
    )
    _add_if_missing(
        db,
        _published_request(
            REQUEST_CLIENT2_PUBLISHED_ID,
            STUB_CLIENT_OTHER_ID,
            _PUBLISHED_B_TITLE,
            _PUBLISHED_B_DESCRIPTION,
            _PUBLISHED_B_BRIEF,
        ),
    )
    # The seed runner calls every module in one session with autoflush disabled. Flush here so
    # later seeds (proposals) can resolve the seeded request IDs.
    db.flush()


def _add_if_missing(db: Session, request: Request) -> None:
    if db.get(Request, request.id) is None:
        db.add(request)


def _draft_request() -> Request:
    return Request(
        id=REQUEST_CLIENT1_DRAFT_ID,
        client_id=STUB_CLIENT_ID,
        description=_DRAFT_DESCRIPTION,
        follow_up=[
            {"question": "Who will use the agent, and in which language?", "answer": None},
            {
                "question": "Which documents can you share for the agent to answer from?",
                "answer": None,
            },
            {
                "question": "When should the agent hand the conversation over to a person?",
                "answer": None,
            },
        ],
        status="DRAFT",
    )


def _published_request(
    request_id: UUID,
    client_id: UUID,
    title: str,
    description: str,
    brief: Mapping[str, object],
) -> Request:
    now = datetime.now(UTC)
    return Request(
        id=request_id,
        client_id=client_id,
        title=title,
        description=description,
        follow_up=[
            {"question": "Who will use the agent?", "answer": "Customers visiting our website."},
            {
                "question": "Which documents can the agent use?",
                "answer": "The documents listed in the brief.",
            },
        ],
        brief=dict(brief),
        budget_cents=150_000,
        deadline=_future_deadline(now),
        status="PUBLISHED",
        published_at=now,
    )


def _future_deadline(now: datetime) -> date:
    return now.date() + timedelta(days=30)
