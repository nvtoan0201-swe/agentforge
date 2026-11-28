"""SQLAlchemy queries on the tables of `testchat` only."""

from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import case, func, select, update
from sqlalchemy.orm import Session

from app.modules.testchat.models import ChatMessage, ChatSession, ProjectNote

# ------------------------------------------------------------------ sessions


def insert_session(
    db: Session, project_id: UUID, agent_version_id: UUID, client_id: UUID
) -> ChatSession:
    row = ChatSession(project_id=project_id, agent_version_id=agent_version_id, client_id=client_id)
    db.add(row)
    db.flush()
    db.refresh(row)
    return row


def list_sessions(db: Session, project_id: UUID) -> Sequence[ChatSession]:
    return db.scalars(
        select(ChatSession)
        .where(ChatSession.project_id == project_id)
        .order_by(ChatSession.created_at.desc(), ChatSession.id)
    ).all()


def get_session(
    db: Session, project_id: UUID, session_id: UUID, *, for_update: bool = False
) -> ChatSession | None:
    """A session only when it belongs to the project (research R4)."""
    query = select(ChatSession).where(
        ChatSession.id == session_id, ChatSession.project_id == project_id
    )
    return db.scalar(query.with_for_update() if for_update else query)


def close_open_sessions(
    db: Session, project_id: UUID, *, except_version_id: UUID | None = None
) -> None:
    """Close the project's OPEN sessions, except those of `except_version_id`. Idempotent."""
    statement = update(ChatSession).where(
        ChatSession.project_id == project_id, ChatSession.status == "OPEN"
    )
    if except_version_id is not None:
        statement = statement.where(ChatSession.agent_version_id != except_version_id)
    db.execute(statement.values(status="CLOSED", updated_at=func.now()))


# ------------------------------------------------------------------ messages


def list_messages(db: Session, session_id: UUID) -> Sequence[ChatMessage]:
    """Chronological; the question of one exchange comes before its answer (research R4)."""
    user_first = case((ChatMessage.role == "USER", 0), else_=1)
    return db.scalars(
        select(ChatMessage)
        .where(ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at, user_first, ChatMessage.id)
    ).all()


def add_messages(db: Session, rows: Sequence[ChatMessage]) -> None:
    db.add_all(rows)
    db.flush()


# ------------------------------------------------------------------ notes


def insert_note(db: Session, project_id: UUID, author_id: UUID, content: str) -> ProjectNote:
    row = ProjectNote(project_id=project_id, author_id=author_id, content=content)
    db.add(row)
    db.flush()
    db.refresh(row)
    return row


def list_notes(
    db: Session, project_id: UUID, offset: int, limit: int
) -> tuple[Sequence[ProjectNote], int]:
    """A page of the project's notes, oldest first, and the total count."""
    rows = db.scalars(
        select(ProjectNote)
        .where(ProjectNote.project_id == project_id)
        .order_by(ProjectNote.created_at, ProjectNote.id)
        .offset(offset)
        .limit(limit)
    ).all()
    total = db.scalar(
        select(func.count()).select_from(ProjectNote).where(ProjectNote.project_id == project_id)
    )
    return rows, int(total or 0)
