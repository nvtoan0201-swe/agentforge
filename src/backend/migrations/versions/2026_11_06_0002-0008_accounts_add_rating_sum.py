"""accounts: add rating sum

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-06 00:02:00

`record_rating` used to rebuild the total from the rounded `rating_avg`, so the error grew with
every review. `rating_sum` keeps the exact total. Existing rows are filled from the average.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "builder_profiles",
        sa.Column("rating_sum", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute("UPDATE builder_profiles SET rating_sum = round(rating_avg * rating_count)")
    op.create_check_constraint(
        "rating_sum_range",
        "builder_profiles",
        "rating_sum BETWEEN rating_count AND 5 * rating_count",
    )


def downgrade() -> None:
    op.drop_constraint(
        op.f("ck_builder_profiles_rating_sum_range"), "builder_profiles", type_="check"
    )
    op.drop_column("builder_profiles", "rating_sum")
