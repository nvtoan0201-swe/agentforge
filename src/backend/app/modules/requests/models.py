"""SQLAlchemy models of the tables of `requests` (data-model.md, Section 3.2)."""

from datetime import date, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, Date, DateTime, Index, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, TimestampsMixin, UuidPrimaryKeyMixin

# Full-text document of `ix_requests_search`; keyword filtering must use the same expression.
SEARCH_CONFIG = "english"
SEARCH_DOCUMENT = (
    f"to_tsvector('{SEARCH_CONFIG}', coalesce(title, '') || ' ' || coalesce(brief->>'goal', ''))"
)


class Request(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "requests"

    client_id: Mapped[UUID] = mapped_column(nullable=False, index=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    follow_up: Mapped[list[dict[str, Any]]] = mapped_column(JSONB, nullable=False)
    brief: Mapped[dict[str, Any] | None] = mapped_column(JSONB, nullable=True)
    budget_cents: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="DRAFT")
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT', 'PUBLISHED', 'ASSIGNED', 'CANCELLED')",
            name="status",
        ),
        CheckConstraint(
            "budget_cents IS NULL OR budget_cents > 0",
            name="budget_positive",
        ),
        CheckConstraint(
            "char_length(description) BETWEEN 20 AND 5000",
            name="description_length",
        ),
        CheckConstraint(
            "title IS NULL OR char_length(title) BETWEEN 1 AND 120",
            name="title_length",
        ),
        Index("ix_requests_status_published_at", "status", text("published_at DESC")),
        Index(
            "ix_requests_search",
            text(SEARCH_DOCUMENT),
            postgresql_using="gin",
        ),
    )
