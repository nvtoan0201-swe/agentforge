"""Deterministic projects consumed by the agents seed; replay has no money side effects."""

from datetime import UTC, datetime
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy.orm import Session

from app.modules.accounts.service import (
    SEED_BUILDER2_ID,
    STUB_BUILDER_ID,
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
)
from app.modules.proposals import repository
from app.modules.proposals.models import Project, Proposal
from app.modules.requests.service import RequestService
from app.modules.wallet.service import EscrowService

PROJECT_IN_PROGRESS_ID = uuid5(NAMESPACE_URL, "agentforge:project:client2-builder1")
PROJECT_APPROVED_ID = uuid5(NAMESPACE_URL, "agentforge:project:client1-builder2")


def seed(db: Session) -> None:
    _project(
        db, "client2", STUB_CLIENT_OTHER_ID, STUB_BUILDER_ID, PROJECT_IN_PROGRESS_ID, approved=False
    )
    _project(db, "client1", STUB_CLIENT_ID, SEED_BUILDER2_ID, PROJECT_APPROVED_ID, approved=True)


def _project(
    db: Session, key: str, client_id: UUID, builder_id: UUID, project_id: UUID, *, approved: bool
) -> None:
    request_id = uuid5(NAMESPACE_URL, f"agentforge:request:{key}-published")
    if repository.project_for_request(db, request_id) is not None:
        return
    RequestService().require_published(db, request_id)
    proposal = Proposal(
        id=uuid5(NAMESPACE_URL, f"agentforge:proposal:{key}:accepted"),
        request_id=request_id,
        builder_id=builder_id,
        cover_letter="I will build an assistant grounded in your business documents.",
        price_cents=150_000,
        estimated_days=14,
        status="ACCEPTED",
    )
    db.add(proposal)
    RequestService().add_proposal(db, request_id)
    if approved:
        db.add(
            Proposal(
                id=uuid5(NAMESPACE_URL, f"agentforge:proposal:{key}:rejected"),
                request_id=request_id,
                builder_id=STUB_BUILDER_ID,
                cover_letter="I can build your assistant with the supplied documents.",
                price_cents=180_000,
                estimated_days=21,
                status="REJECTED",
            )
        )
        RequestService().add_proposal(db, request_id)
    db.flush()
    row = Project(
        id=project_id,
        request_id=request_id,
        proposal_id=proposal.id,
        client_id=client_id,
        builder_id=builder_id,
        price_cents=proposal.price_cents,
        status="APPROVED" if approved else "IN_PROGRESS",
        latest_version_no=1 if approved else 0,
        approved_at=datetime.now(UTC) if approved else None,
    )
    db.add(row)
    db.flush()
    EscrowService().hold(db, row.id, client_id, builder_id, row.price_cents)
    RequestService().mark_assigned(db, request_id, builder_id)
    if approved:
        # The following agents seed creates the matching approved version. No runtime events here.
        EscrowService().release(db, row.id)
    db.flush()
