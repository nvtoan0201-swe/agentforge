"""admin: create violation_reports

Revision ID: 0010
Revises: 0009
Create Date: 2026-11-10 00:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "violation_reports",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id"), nullable=False),
        sa.Column("reporter_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="OPEN"),
        sa.Column("resolution", sa.Text(), nullable=True),
        sa.Column("resolution_note", sa.Text(), nullable=True),
        sa.Column("resolved_by", sa.Uuid(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.CheckConstraint(
            "reason IN ('NON_DELIVERY', 'POOR_QUALITY', 'ABUSE', 'OTHER')", name="reason"
        ),
        sa.CheckConstraint("status IN ('OPEN', 'RESOLVED')", name="status"),
        sa.CheckConstraint(
            "resolution IS NULL OR resolution IN ('RELEASE', 'REFUND', 'DISMISS')",
            name="resolution",
        ),
        sa.CheckConstraint(
            "char_length(description) BETWEEN 20 AND 2000", name="description_length"
        ),
        sa.CheckConstraint(
            "resolution_note IS NULL OR char_length(resolution_note) BETWEEN 1 AND 2000",
            name="resolution_note_length",
        ),
        sa.CheckConstraint(
            "(status = 'OPEN' AND resolution IS NULL AND resolution_note IS NULL "
            "AND resolved_by IS NULL AND resolved_at IS NULL) OR "
            "(status = 'RESOLVED' AND resolution IS NOT NULL AND resolution_note IS NOT NULL "
            "AND resolved_by IS NOT NULL AND resolved_at IS NOT NULL)",
            name="resolved_fields",
        ),
    )
    op.create_index("ix_violation_reports_project_id", "violation_reports", ["project_id"])
    op.create_index(
        "uq_violation_reports_open_project",
        "violation_reports",
        ["project_id"],
        unique=True,
        postgresql_where=sa.text("status = 'OPEN'"),
    )
    op.create_index(
        "ix_violation_reports_status_created_at", "violation_reports", ["status", "created_at"]
    )


def downgrade() -> None:
    op.drop_table("violation_reports")
