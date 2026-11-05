"""wallet: create wallets, transactions and escrows

Revision ID: 7c1e4a9b2d50
Revises: 0001
Create Date: 2026-11-03 00:00:00

Tables of data-model.md, Section 3.6, followed by the single platform wallet (Section 4).
Foreign keys to `users` and `projects` are added by a later `wallet:` migration, once features
002 and 005 have created those tables.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "7c1e4a9b2d50"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TRANSACTION_TYPES = (
    "'TOPUP', 'ESCROW_HOLD', 'ESCROW_RELEASE', 'PLATFORM_FEE', "
    "'ESCROW_REFUND', 'USAGE_CHARGE', 'USAGE_REVENUE'"
)


def _timestamps() -> list[sa.Column[object]]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    ]


def upgrade() -> None:
    op.create_table(
        "wallets",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("balance_cents", sa.BigInteger(), nullable=False),
        *_timestamps(),
        sa.CheckConstraint("balance_cents >= 0", name=op.f("ck_wallets_balance_not_negative")),
        sa.CheckConstraint("kind IN ('USER', 'PLATFORM')", name=op.f("ck_wallets_kind")),
        sa.CheckConstraint(
            "(kind = 'USER' AND user_id IS NOT NULL) OR (kind = 'PLATFORM' AND user_id IS NULL)",
            name=op.f("ck_wallets_owner_matches_kind"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_wallets")),
        sa.UniqueConstraint("user_id", name=op.f("uq_wallets_user_id")),
    )
    op.create_index(
        "uq_wallets_single_platform",
        "wallets",
        ["kind"],
        unique=True,
        postgresql_where=sa.text("kind = 'PLATFORM'"),
    )

    op.create_table(
        "escrows",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("builder_id", sa.Uuid(), nullable=False),
        sa.Column("amount_cents", sa.BigInteger(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("settled_at", sa.DateTime(timezone=True), nullable=True),
        *_timestamps(),
        sa.CheckConstraint("amount_cents > 0", name=op.f("ck_escrows_amount_positive")),
        sa.CheckConstraint(
            "status IN ('HELD', 'RELEASED', 'REFUNDED')", name=op.f("ck_escrows_status")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_escrows")),
        sa.UniqueConstraint("project_id", name=op.f("uq_escrows_project_id")),
    )
    op.create_index(op.f("ix_escrows_client_id"), "escrows", ["client_id"])
    op.create_index(op.f("ix_escrows_builder_id"), "escrows", ["builder_id"])

    op.create_table(
        "transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.clock_timestamp(),
            nullable=False,
        ),
        sa.Column("wallet_id", sa.Uuid(), nullable=False),
        sa.Column("type", sa.Text(), nullable=False),
        sa.Column("amount_cents", sa.BigInteger(), nullable=False),
        sa.Column("balance_after_cents", sa.BigInteger(), nullable=False),
        sa.Column("project_id", sa.Uuid(), nullable=True),
        sa.Column("escrow_id", sa.Uuid(), nullable=True),
        sa.Column("description", sa.Text(), nullable=False),
        sa.CheckConstraint("amount_cents <> 0", name=op.f("ck_transactions_amount_not_zero")),
        sa.CheckConstraint(f"type IN ({TRANSACTION_TYPES})", name=op.f("ck_transactions_type")),
        sa.ForeignKeyConstraint(
            ["wallet_id"], ["wallets.id"], name=op.f("fk_transactions_wallet_id_wallets")
        ),
        sa.ForeignKeyConstraint(
            ["escrow_id"], ["escrows.id"], name=op.f("fk_transactions_escrow_id_escrows")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_transactions")),
    )
    op.create_index(
        "ix_transactions_wallet_id_created_at",
        "transactions",
        ["wallet_id", sa.text("created_at DESC")],
    )
    op.create_index(op.f("ix_transactions_project_id"), "transactions", ["project_id"])
    op.create_index(op.f("ix_transactions_escrow_id"), "transactions", ["escrow_id"])

    op.execute(
        "INSERT INTO wallets (id, user_id, kind, balance_cents) "
        "VALUES (gen_random_uuid(), NULL, 'PLATFORM', 0)"
    )


def downgrade() -> None:
    op.drop_table("transactions")
    op.drop_table("escrows")
    op.drop_index("uq_wallets_single_platform", table_name="wallets")
    op.drop_table("wallets")
