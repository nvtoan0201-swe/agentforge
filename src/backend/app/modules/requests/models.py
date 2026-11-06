"""SQLAlchemy models of the tables of `requests` (data-model.md, Section 3.2)."""

from datetime import date, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, Date, DateTime, Index, Integer, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, TimestampsMixin, UuidPrimaryKeyMixin

# Full-text document of `ix_requests_search`; keyword filtering must use the same expression.
# Written the way PostgreSQL prints it back, so `alembic check` sees no difference.
SEARCH_CONFIG = "english"
SEARCH_DOCUMENT = (
    f"to_tsvector('{SEARCH_CONFIG}'::regconfig, "
    "(COALESCE(title, ''::text) || ' '::text) || COALESCE(brief ->> 'goal'::text, ''::text))"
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
    # Kept by `proposals` through RequestService, because `requests` must not call `proposals`.
    proposal_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")
    assigned_builder_id: Mapped[UUID | None] = mapped_column(nullable=True)

    __table_args__ = (
        CheckConstraint(
            "status IN ('DRAFT', 'PUBLISHED', 'ASSIGNED', 'CANCELLED')",
            name="status",
        ),
        CheckConstraint(
            "budget_cents IS NULL OR budget_cents > 0",
            name="budget_positive",
        ),
        CheckConstraint("proposal_count >= 0", name="proposal_count_non_negative"),
        CheckConstraint(
            "(status = 'ASSIGNED') = (assigned_builder_id IS NOT NULL)",
            name="assigned_builder",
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
