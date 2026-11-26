from datetime import date, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    BigInteger,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Text,
    UniqueConstraint,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, CreatedAtMixin, TimestampsMixin, UuidPrimaryKeyMixin


class Deployment(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "deployments"
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), unique=True)
    client_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    agent_version_id: Mapped[UUID] = mapped_column(ForeignKey("agent_versions.id"), index=True)
    public_key: Mapped[str] = mapped_column(Text, unique=True)
    status: Mapped[str] = mapped_column(Text, server_default="ACTIVE")
    welcome_message: Mapped[str] = mapped_column(Text, server_default="Hi! How can I help you?")
    allowed_origins: Mapped[list[str]] = mapped_column(ARRAY(Text), server_default="{}")
    daily_message_limit: Mapped[int]
    answers_today: Mapped[int] = mapped_column(server_default="0")
    usage_date: Mapped[date] = mapped_column(
        server_default=text("(now() AT TIME ZONE 'UTC')::date")
    )
    total_answers: Mapped[int] = mapped_column(server_default="0")
    total_charged_cents: Mapped[int] = mapped_column(BigInteger, server_default="0")
    last_issue: Mapped[str | None] = mapped_column(Text)
    last_issue_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint("status IN ('ACTIVE','PAUSED')", name="status"),
        CheckConstraint("char_length(welcome_message) BETWEEN 1 AND 300", name="welcome_length"),
        CheckConstraint("cardinality(allowed_origins) <= 10", name="origins_count"),
        CheckConstraint("daily_message_limit BETWEEN 1 AND 1000", name="daily_limit"),
        CheckConstraint(
            "last_issue IN ('OUT_OF_CREDIT','DAILY_LIMIT','GLOBAL_LIMIT')", name="last_issue"
        ),
    )


class VisitorConversation(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "visitor_conversations"
    deployment_id: Mapped[UUID] = mapped_column(ForeignKey("deployments.id"))
    token_hash: Mapped[str] = mapped_column(Text, unique=True)
    channel: Mapped[str] = mapped_column(Text)
    parent_origin: Mapped[str | None] = mapped_column(Text)
    message_count: Mapped[int] = mapped_column(server_default="0")
    handoff_requested: Mapped[bool] = mapped_column(server_default="false")
    last_message_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint("channel IN ('LINK','WIDGET')", name="channel"),
        Index(
            "ix_visitor_conversations_deployment_last_message",
            "deployment_id",
            text("last_message_at DESC"),
        ),
    )


class VisitorMessage(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "visitor_messages"
    conversation_id: Mapped[UUID] = mapped_column(ForeignKey("visitor_conversations.id"))
    role: Mapped[str] = mapped_column(Text)
    content: Mapped[str] = mapped_column(Text)
    skill_key: Mapped[str | None] = mapped_column(Text)
    citations: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default="[]")
    actions: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, server_default="[]")
    handoff: Mapped[bool] = mapped_column(server_default="false")
    charged_cents: Mapped[int | None] = mapped_column(BigInteger)
    prompt_tokens: Mapped[int | None]
    completion_tokens: Mapped[int | None]

    __table_args__ = (
        CheckConstraint("role IN ('USER','AGENT')", name="role"),
        Index("ix_visitor_messages_conversation_created", "conversation_id", "created_at"),
    )


class Review(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "reviews"
    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"))
    reviewer_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    reviewee_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    rating: Mapped[int]
    comment: Mapped[str | None] = mapped_column(Text)

    __table_args__ = (
        UniqueConstraint("project_id", "reviewer_id"),
        CheckConstraint("rating BETWEEN 1 AND 5", name="rating"),
        CheckConstraint("char_length(comment) <= 1000", name="comment_length"),
        Index("ix_reviews_reviewee_created", "reviewee_id", text("created_at DESC")),
    )
