"""Queries of the public hosted chat (AF-79). Only the tables of `delivery` are read or written."""

from collections.abc import Sequence
from datetime import date, datetime
from uuid import UUID

from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.modules.delivery.models import Deployment, VisitorConversation, VisitorMessage

# One fixed key of a transaction-level advisory lock: it serialises the charge step of every
# hosted answer, so the platform-wide daily limit stays exact (research R3).
PLATFORM_USAGE_LOCK_KEY = 9_009_001


def get_deployment(db: Session, deployment_id: UUID, for_update: bool = False) -> Deployment | None:
    query = select(Deployment).where(Deployment.id == deployment_id)
    return db.scalar(query.with_for_update() if for_update else query)


def get_conversation(
    db: Session, conversation_id: UUID, for_update: bool = False
) -> VisitorConversation | None:
    query = select(VisitorConversation).where(VisitorConversation.id == conversation_id)
    return db.scalar(query.with_for_update() if for_update else query)


def lock_platform_usage(db: Session) -> None:
    db.execute(text("SELECT pg_advisory_xact_lock(:key)"), {"key": PLATFORM_USAGE_LOCK_KEY})


def platform_answers_today(db: Session, today: date) -> int:
    total = db.scalar(
        select(func.coalesce(func.sum(Deployment.answers_today), 0)).where(
            Deployment.usage_date == today
        )
    )
    return int(total or 0)


def insert_conversation(
    db: Session, deployment_id: UUID, token_hash: str, channel: str, parent_origin: str | None
) -> VisitorConversation:
    row = VisitorConversation(
        deployment_id=deployment_id,
        token_hash=token_hash,
        channel=channel,
        parent_origin=parent_origin,
    )
    db.add(row)
    db.flush()
    return row


def list_messages(db: Session, conversation_id: UUID) -> Sequence[VisitorMessage]:
    return db.scalars(
        select(VisitorMessage)
        .where(VisitorMessage.conversation_id == conversation_id)
        .order_by(VisitorMessage.created_at, VisitorMessage.id)
    ).all()


def add_messages(db: Session, rows: Sequence[VisitorMessage]) -> None:
    db.add_all(rows)
    db.flush()


def set_last_issue(db: Session, deployment_id: UUID, issue: str, at: datetime) -> None:
    row = get_deployment(db, deployment_id, for_update=True)
    if row is not None:
        row.last_issue = issue
        row.last_issue_at = at
