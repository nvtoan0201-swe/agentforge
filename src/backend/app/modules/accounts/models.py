"""SQLAlchemy models of the tables of `accounts` (data-model.md, Section 3.1)."""

from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import (
    CheckConstraint,
    Computed,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    Text,
    text,
)
from sqlalchemy.dialects.postgresql import ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, CreatedAtMixin, TimestampsMixin, UuidPrimaryKeyMixin


class User(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "users"

    email: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="ACTIVE")
    failed_login_count: Mapped[int] = mapped_column(
        Integer, nullable=False, server_default=text("0")
    )
    failed_login_window_started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("email = lower(email)", name="email_lowercase"),
        CheckConstraint("char_length(display_name) BETWEEN 2 AND 80", name="display_name_length"),
        CheckConstraint("role IN ('CLIENT', 'BUILDER', 'ADMIN')", name="role"),
        CheckConstraint("status IN ('ACTIVE', 'BLOCKED')", name="status"),
        CheckConstraint("failed_login_count >= 0", name="failed_login_count_nonnegative"),
    )


class RefreshToken(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "refresh_tokens"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    replaced_by_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("refresh_tokens.id", ondelete="SET NULL"), nullable=True, index=True
    )


class PasswordResetToken(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "password_reset_tokens"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    token_hash: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


# Generated column `builder_profiles.rating_avg` (migration 0008).
RATING_AVG = (
    "CASE WHEN rating_count = 0 THEN 0 ELSE round(rating_sum::numeric / rating_count, 2) END"
)


class BuilderProfile(TimestampsMixin, Base):
    __tablename__ = "builder_profiles"

    user_id: Mapped[UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), primary_key=True
    )
    headline: Mapped[str] = mapped_column(Text, nullable=False)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    skills: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False)
    portfolio: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB, nullable=False, server_default=text("'[]'::jsonb")
    )
    approval_status: Mapped[str] = mapped_column(
        Text, nullable=False, server_default="PENDING", index=True
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    rating_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    # Exact total of all ratings. PostgreSQL derives `rating_avg` from it, so it never drifts.
    rating_sum: Mapped[int] = mapped_column(Integer, nullable=False, server_default=text("0"))
    rating_avg: Mapped[Decimal] = mapped_column(Numeric(3, 2), Computed(RATING_AVG, persisted=True))

    __table_args__ = (
        CheckConstraint("char_length(headline) BETWEEN 1 AND 120", name="headline_length"),
        CheckConstraint("bio IS NULL OR char_length(bio) <= 2000", name="bio_length"),
        CheckConstraint("cardinality(skills) BETWEEN 1 AND 20", name="skills_count"),
        CheckConstraint(
            "approval_status IN ('PENDING', 'APPROVED', 'REJECTED')",
            name="approval_status",
        ),
        CheckConstraint("rating_count >= 0", name="rating_count_nonnegative"),
        CheckConstraint(
            "rating_sum BETWEEN rating_count AND 5 * rating_count", name="rating_sum_range"
        ),
    )
