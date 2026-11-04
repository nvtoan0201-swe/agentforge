"""Seed tests for `requests` (data-model.md, Section 6)."""

from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_CLIENT_ID, STUB_CLIENT_OTHER_ID
from app.modules.requests.models import Request
from app.modules.requests.seed import (
    REQUEST_CLIENT1_DRAFT_ID,
    REQUEST_CLIENT1_PUBLISHED_ID,
    REQUEST_CLIENT2_PUBLISHED_ID,
    seed,
)


def test_seed_creates_three_complete_requests_idempotently(db: Session) -> None:
    seed(db)
    seed(db)
    db.flush()

    rows = list(db.scalars(select(Request).order_by(Request.id)))
    by_id = {row.id: row for row in rows}

    assert len(rows) == 3
    assert set(by_id) == {
        REQUEST_CLIENT1_DRAFT_ID,
        REQUEST_CLIENT1_PUBLISHED_ID,
        REQUEST_CLIENT2_PUBLISHED_ID,
    }

    draft = by_id[REQUEST_CLIENT1_DRAFT_ID]
    assert draft.client_id == STUB_CLIENT_ID
    assert draft.status == "DRAFT"
    assert draft.title is None
    assert draft.brief is None
    assert draft.budget_cents is None
    assert draft.deadline is None
    assert draft.published_at is None
    assert 2 <= len(draft.follow_up) <= 3
    assert all(item["answer"] is None for item in draft.follow_up)

    for request_id in (REQUEST_CLIENT1_PUBLISHED_ID, REQUEST_CLIENT2_PUBLISHED_ID):
        published = by_id[request_id]
        assert published.status == "PUBLISHED"
        assert published.title
        assert published.brief is not None
        assert published.brief["goal"]
        assert published.brief["scope"]
        assert published.brief["sampleQuestions"]
        assert published.budget_cents is not None and published.budget_cents > 0
        assert published.deadline is not None
        assert published.published_at is not None
        assert all(item["answer"] for item in published.follow_up)

    assert by_id[REQUEST_CLIENT1_PUBLISHED_ID].client_id == STUB_CLIENT_ID
    assert by_id[REQUEST_CLIENT2_PUBLISHED_ID].client_id == STUB_CLIENT_OTHER_ID


def test_seed_ids_are_deterministic_uuid5_values() -> None:
    assert uuid5(NAMESPACE_URL, "agentforge:request:client1-draft") == REQUEST_CLIENT1_DRAFT_ID
    assert (
        uuid5(NAMESPACE_URL, "agentforge:request:client1-published") == REQUEST_CLIENT1_PUBLISHED_ID
    )
    assert (
        uuid5(NAMESPACE_URL, "agentforge:request:client2-published") == REQUEST_CLIENT2_PUBLISHED_ID
    )
