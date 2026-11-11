"""merge wallet and 0003 heads

Revision ID: 50e6155b1ea4
Revises: 7c1e4a9b2d50, 0003
Create Date: 2026-11-05 08:35:24.058505

Joins the wallet branch (7c1e4a9b2d50) and the agents branch (0003). No schema change.
"""

from collections.abc import Sequence

revision: str = "50e6155b1ea4"
down_revision: str | Sequence[str] | None = ("7c1e4a9b2d50", "0003")
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
