"""merge

Revision ID: 50e6155b1ea4
Revises: 7c1e4a9b2d50, 0003
Create Date: 2026-11-05 08:35:24.058505

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
import pgvector.sqlalchemy


# revision identifiers, used by Alembic.
revision: str = '50e6155b1ea4'
down_revision: Union[str, Sequence[str], None] = ('7c1e4a9b2d50', '0003')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
