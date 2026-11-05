"""SQLAlchemy models of the tables of `wallet` (data-model.md, Section 3.6).

This module is imported by `migrations/env.py` so that Alembic autogenerate sees the models.

`user_id`, `project_id`, `client_id` and `builder_id` have no foreign key yet, because the `users`
and `projects` tables belong to features 002 and 005. A later `wallet:` migration adds the foreign
keys once those tables are on `main`.
"""

import uuid
from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, DateTime, ForeignKey, Index, Text, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.db import Base, CreatedAtMixin, TimestampsMixin, UuidPrimaryKeyMixin

WALLET_KINDS = ("USER", "PLATFORM")
TRANSACTION_TYPES = (
    "TOPUP",
    "ESCROW_HOLD",
    "ESCROW_RELEASE",
    "PLATFORM_FEE",
    "ESCROW_REFUND",
    "USAGE_CHARGE",
    "USAGE_REVENUE",
)
ESCROW_STATUSES = ("HELD", "RELEASED", "REFUNDED")


def _in_list(column: str, values: tuple[str, ...]) -> str:
    quoted = ", ".join(f"'{value}'" for value in values)
    return f"{column} IN ({quoted})"


class Wallet(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "wallets"
    __table_args__ = (
        CheckConstraint("balance_cents >= 0", name="balance_not_negative"),
        CheckConstraint(_in_list("kind", WALLET_KINDS), name="kind"),
        CheckConstraint(
            "(kind = 'USER' AND user_id IS NOT NULL) OR (kind = 'PLATFORM' AND user_id IS NULL)",
            name="owner_matches_kind",
        ),
        Index(
            "uq_wallets_single_platform",
            "kind",
            unique=True,
            postgresql_where=text("kind = 'PLATFORM'"),
        ),
    )

    user_id: Mapped[uuid.UUID | None] = mapped_column(unique=True)
    kind: Mapped[str] = mapped_column(Text)
    balance_cents: Mapped[int] = mapped_column(BigInteger, default=0)


class Escrow(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "escrows"
    __table_args__ = (
        CheckConstraint("amount_cents > 0", name="amount_positive"),
        CheckConstraint(_in_list("status", ESCROW_STATUSES), name="status"),
    )

    project_id: Mapped[uuid.UUID] = mapped_column(unique=True)
    client_id: Mapped[uuid.UUID] = mapped_column(index=True)
    builder_id: Mapped[uuid.UUID] = mapped_column(index=True)
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    status: Mapped[str] = mapped_column(Text)
    settled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Transaction(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    """Append-only ledger row. Rows are never updated or deleted."""

    __tablename__ = "transactions"
    __table_args__ = (
        CheckConstraint("amount_cents <> 0", name="amount_not_zero"),
        CheckConstraint(_in_list("type", TRANSACTION_TYPES), name="type"),
        Index("ix_transactions_wallet_id_created_at", "wallet_id", text("created_at DESC")),
    )

    # clock_timestamp() rather than now(): rows written in one database transaction still get
    # distinct, increasing times, so the history is shown in the real order.
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.clock_timestamp(), nullable=False
    )
    wallet_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("wallets.id"))
    type: Mapped[str] = mapped_column(Text)
    amount_cents: Mapped[int] = mapped_column(BigInteger)
    balance_after_cents: Mapped[int] = mapped_column(BigInteger)
    project_id: Mapped[uuid.UUID | None] = mapped_column(index=True)
    escrow_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("escrows.id"), index=True)
    description: Mapped[str] = mapped_column(Text)
