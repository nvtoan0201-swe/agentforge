"""proposals: create proposals and projects

Revision ID: 0005
Revises: 0004
Project version counter depends on design PR #59.
"""
from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def timestamps() -> list[sa.Column]:
    return [sa.Column(name, sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now())
            for name in ("created_at", "updated_at")]


def upgrade() -> None:
    op.create_table(
        "proposals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("request_id", sa.Uuid(), sa.ForeignKey("requests.id"), nullable=False),
        sa.Column("builder_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("cover_letter", sa.Text(), nullable=False),
        sa.Column("price_cents", sa.BigInteger(), nullable=False),
        sa.Column("estimated_days", sa.Integer(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="SUBMITTED"),
        *timestamps(),
        sa.UniqueConstraint("request_id", "builder_id"),
        sa.CheckConstraint("status IN ('SUBMITTED', 'ACCEPTED', 'REJECTED', 'WITHDRAWN')", name="status"),
        sa.CheckConstraint("char_length(cover_letter) BETWEEN 20 AND 3000", name="cover_letter_length"),
        sa.CheckConstraint("price_cents > 0", name="price_positive"),
        sa.CheckConstraint("estimated_days BETWEEN 1 AND 365", name="estimated_days_range"),
    )
    for field in ("request_id", "builder_id"):
        op.create_index(f"ix_proposals_{field}", "proposals", [field])
    op.create_table(
        "projects",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("request_id", sa.Uuid(), sa.ForeignKey("requests.id"), nullable=False, unique=True),
        sa.Column("proposal_id", sa.Uuid(), sa.ForeignKey("proposals.id"), nullable=False, unique=True),
        sa.Column("client_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("builder_id", sa.Uuid(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("price_cents", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False, server_default="IN_PROGRESS"),
        sa.Column("status_before_dispute", sa.Text(), nullable=True),
        sa.Column("revision_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("latest_version_no", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("cancelled_at", sa.DateTime(timezone=True), nullable=True),
        *timestamps(),
        sa.CheckConstraint("status IN ('IN_PROGRESS', 'SUBMITTED', 'REVISION_REQUESTED', 'APPROVED', 'CANCELLED', 'DISPUTED')", name="status"),
        sa.CheckConstraint("revision_count BETWEEN 0 AND 2", name="revision_count_range"),
        sa.CheckConstraint("latest_version_no >= 0", name="latest_version_no_nonnegative"),
        sa.CheckConstraint("price_cents > 0", name="price_positive"),
        sa.CheckConstraint("status_before_dispute IS NULL OR status_before_dispute IN ('IN_PROGRESS', 'SUBMITTED', 'REVISION_REQUESTED')", name="previous_status"),
    )
    for field in ("client_id", "builder_id", "status"):
        op.create_index(f"ix_projects_{field}", "projects", [field])


def downgrade() -> None:
    op.drop_table("projects")
    op.drop_table("proposals")
