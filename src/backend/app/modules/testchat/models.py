"""SQLAlchemy models of the tables of `testchat` (data-model.md, Section 3.5).

Models subclass `app.shared.db.Base`; this module is imported by `migrations/env.py` so that
Alembic autogenerate sees them.
"""

from typing import Any
from uuid import UUID

from sqlalchemy import CheckConstraint, ForeignKey, Index, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, CreatedAtMixin, TimestampsMixin, UuidPrimaryKeyMixin


class ChatSession(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "chat_sessions"
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"))
    agent_version_id: Mapped[UUID] = mapped_column(ForeignKey("agent_versions.id"))
    client_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    message_count: Mapped[int] = mapped_column(server_default="0")
    status: Mapped[str] = mapped_column(Text, server_default="OPEN")

    __table_args__ = (
        CheckConstraint("status IN ('OPEN','CLOSED')", name="status"),
        CheckConstraint("message_count BETWEEN 0 AND 50", name="message_count"),
        Index("ix_chat_sessions_project_created", "project_id", "created_at"),
    )


class ChatMessage(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "chat_messages"
    session_id: Mapped[UUID] = mapped_column(ForeignKey("chat_sessions.id"))
    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    skill_key: Mapped[str | None] = mapped_column(Text)
    citations: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONB)
    actions: Mapped[list[dict[str, Any]] | None] = mapped_column(JSONB)
    handoff: Mapped[bool] = mapped_column(server_default="false")

    __table_args__ = (
        CheckConstraint("role IN ('USER','AGENT')", name="role"),
        CheckConstraint(
            "role <> 'USER' OR char_length(content) BETWEEN 1 AND 2000", name="user_content_length"
        ),
        Index("ix_chat_messages_session_created", "session_id", "created_at"),
    )


class ProjectNote(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "project_notes"
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"))
    author_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    content: Mapped[str] = mapped_column(Text)

    __table_args__ = (
        CheckConstraint("char_length(content) BETWEEN 1 AND 2000", name="content_length"),
        Index("ix_project_notes_project_created", "project_id", "created_at"),
    )
