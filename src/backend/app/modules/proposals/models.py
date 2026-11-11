"""Tables owned by proposals; the project counter follows design PR #59."""

from datetime import datetime
from uuid import UUID

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, TimestampsMixin, UuidPrimaryKeyMixin


class Proposal(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "proposals"

    request_id: Mapped[UUID] = mapped_column(ForeignKey("requests.id"), index=True)
    builder_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    cover_letter: Mapped[str] = mapped_column(Text)
    price_cents: Mapped[int] = mapped_column(BigInteger)
    estimated_days: Mapped[int]
    status: Mapped[str] = mapped_column(Text, default="SUBMITTED", server_default="SUBMITTED")

    __table_args__ = (
        UniqueConstraint("request_id", "builder_id"),
        CheckConstraint(
            "status IN ('SUBMITTED', 'ACCEPTED', 'REJECTED', 'WITHDRAWN')", name="status"
        ),
        CheckConstraint(
            "char_length(cover_letter) BETWEEN 20 AND 3000", name="cover_letter_length"
        ),
        CheckConstraint("price_cents > 0", name="price_positive"),
        CheckConstraint("estimated_days BETWEEN 1 AND 365", name="estimated_days_range"),
    )


class Project(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "projects"

    request_id: Mapped[UUID] = mapped_column(ForeignKey("requests.id"), unique=True)
    proposal_id: Mapped[UUID] = mapped_column(ForeignKey("proposals.id"), unique=True)
    client_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    builder_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), index=True)
    price_cents: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(
        Text, default="IN_PROGRESS", server_default="IN_PROGRESS", index=True
    )
    status_before_dispute: Mapped[str | None] = mapped_column(Text)
    revision_count: Mapped[int] = mapped_column(default=0, server_default="0")
    latest_version_no: Mapped[int] = mapped_column(default=0, server_default="0")
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint(
            "status IN ('IN_PROGRESS', 'SUBMITTED', 'REVISION_REQUESTED', "
            "'APPROVED', 'CANCELLED', 'DISPUTED')",
            name="status",
        ),
        CheckConstraint("revision_count BETWEEN 0 AND 2", name="revision_count_range"),
        CheckConstraint("latest_version_no >= 0", name="latest_version_no_nonnegative"),
        CheckConstraint("price_cents > 0", name="price_positive"),
        CheckConstraint(
            "status_before_dispute IS NULL OR status_before_dispute IN "
            "('IN_PROGRESS', 'SUBMITTED', 'REVISION_REQUESTED')",
            name="previous_status",
        ),
    )
