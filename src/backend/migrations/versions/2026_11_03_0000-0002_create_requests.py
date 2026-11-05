"""requests: create requests

Revision ID: 0002
Revises: 0001
Create Date: 2026-11-03 00:00:00

The table follows data-model.md, Section 3.2. `client_id` has no foreign key yet because the
`users` table belongs to feature 002; the constraint is added by that feature's migration.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "requests",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("follow_up", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("brief", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("budget_cents", sa.BigInteger(), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("status", sa.Text(), server_default="DRAFT", nullable=False),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "status IN ('DRAFT', 'PUBLISHED', 'ASSIGNED', 'CANCELLED')",
            name="ck_requests_status",
        ),
        sa.CheckConstraint(
            "budget_cents IS NULL OR budget_cents > 0",
            name="ck_requests_budget_positive",
        ),
        sa.CheckConstraint(
            "char_length(description) BETWEEN 20 AND 5000",
            name="ck_requests_description_length",
        ),
        sa.CheckConstraint(
            "title IS NULL OR char_length(title) BETWEEN 1 AND 120",
            name="ck_requests_title_length",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_requests"),
    )
    op.create_index("ix_requests_client_id", "requests", ["client_id"], unique=False)
    op.create_index(
        "ix_requests_status_published_at",
        "requests",
        ["status", sa.text("published_at DESC")],
        unique=False,
    )
    op.create_index(
        "ix_requests_search",
        "requests",
        [
            sa.text(
                "to_tsvector('english', coalesce(title, '') || ' ' || coalesce(brief->>'goal', ''))"
            )
        ],
        unique=False,
        postgresql_using="gin",
    )


def downgrade() -> None:
    op.drop_table("requests")
