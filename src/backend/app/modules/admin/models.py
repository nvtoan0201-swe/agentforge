"""SQLAlchemy models of the tables of `admin` (data-model.md, Section 3.7).

This module is imported by `migrations/env.py` so that Alembic autogenerate sees them.
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Text, text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, TimestampsMixin, UuidPrimaryKeyMixin

REPORT_REASONS = ("NON_DELIVERY", "POOR_QUALITY", "ABUSE", "OTHER")
REPORT_STATUSES = ("OPEN", "RESOLVED")
REPORT_RESOLUTIONS = ("RELEASE", "REFUND", "DISMISS")


def _in_list(column: str, values: tuple[str, ...]) -> str:
    return f"{column} IN ({', '.join(repr(value) for value in values)})"


class ViolationReport(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "violation_reports"

    project_id: Mapped[UUID] = mapped_column(ForeignKey("projects.id"), index=True)
    reporter_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    reason: Mapped[str] = mapped_column(Text)
    description: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, default="OPEN", server_default="OPEN")
    resolution: Mapped[str | None] = mapped_column(Text)
    resolution_note: Mapped[str | None] = mapped_column(Text)
    resolved_by: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    __table_args__ = (
        CheckConstraint(_in_list("reason", REPORT_REASONS), name="reason"),
        CheckConstraint(_in_list("status", REPORT_STATUSES), name="status"),
        CheckConstraint(
            f"resolution IS NULL OR {_in_list('resolution', REPORT_RESOLUTIONS)}",
            name="resolution",
        ),
        CheckConstraint("char_length(description) BETWEEN 20 AND 2000", name="description_length"),
        CheckConstraint(
            "resolution_note IS NULL OR char_length(resolution_note) BETWEEN 1 AND 2000",
            name="resolution_note_length",
        ),
        CheckConstraint(
            "(status = 'OPEN' AND resolution IS NULL AND resolution_note IS NULL "
            "AND resolved_by IS NULL AND resolved_at IS NULL) OR "
            "(status = 'RESOLVED' AND resolution IS NOT NULL AND resolution_note IS NOT NULL "
            "AND resolved_by IS NOT NULL AND resolved_at IS NOT NULL)",
            name="resolved_fields",
        ),
        # At most one open report per project, also under concurrent requests.
        Index(
            "uq_violation_reports_open_project",
            "project_id",
            unique=True,
            postgresql_where=text("status = 'OPEN'"),
        ),
        Index("ix_violation_reports_status_created_at", "status", "created_at"),
    )
