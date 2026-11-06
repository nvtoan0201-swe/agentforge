"""wallet: backfill user wallets

Revision ID: 0009
Revises: 0008
Create Date: 2026-11-06 00:03:00

Wallets are created by the `UserRegistered` handler. Users that existed before that handler was
wired (migration 0004 and older databases) have no wallet, so `GET /wallet` returned 404 for them.
This gives each of them an empty wallet.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0009"
down_revision: str | None = "0008"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO wallets (id, user_id, kind, balance_cents)
        SELECT gen_random_uuid(), users.id, 'USER', 0 FROM users
        WHERE NOT EXISTS (SELECT 1 FROM wallets WHERE wallets.user_id = users.id)
        """
    )


def downgrade() -> None:
    """The backfilled wallets cannot be told apart from the others, so they are kept."""
