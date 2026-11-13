"""agents: create builder_ai_keys

Revision ID: 0011
Revises: 0010
Create Date: 2026-11-13 00:00:00

One row per builder who saved their own AI provider for the agent preview (data-model.md,
Section 3.4; architecture.md, ADR-011). The key is stored encrypted.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "builder_ai_keys",
        sa.Column("builder_id", sa.Uuid(), nullable=False),
        sa.Column("base_url", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("api_key_encrypted", sa.Text(), nullable=False),
        sa.Column("api_key_last4", sa.Text(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "base_url LIKE 'https://%' AND char_length(base_url) <= 300",
            name=op.f("ck_builder_ai_keys_base_url_https"),
        ),
        sa.CheckConstraint(
            "char_length(model) BETWEEN 1 AND 100", name=op.f("ck_builder_ai_keys_model_length")
        ),
        sa.CheckConstraint(
            "char_length(api_key_last4) = 4", name=op.f("ck_builder_ai_keys_api_key_last4_length")
        ),
        sa.ForeignKeyConstraint(
            ["builder_id"], ["users.id"], name=op.f("fk_builder_ai_keys_builder_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_builder_ai_keys")),
        sa.UniqueConstraint("builder_id", name=op.f("uq_builder_ai_keys_builder_id")),
    )


def downgrade() -> None:
    op.drop_table("builder_ai_keys")
