"""accounts: add rating sum

Revision ID: 0008
Revises: 0007
Create Date: 2026-11-06 00:02:00

`record_rating` used to rebuild the total from the rounded `rating_avg`, so the error grew with
every review. `rating_sum` keeps the exact total, and `rating_avg` becomes a generated column
derived from it. Existing rows are filled from the old average.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0008"
down_revision: str | None = "0007"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RATING_AVG = "CASE WHEN rating_count = 0 THEN 0 ELSE round(rating_sum::numeric / rating_count, 2) END"


def upgrade() -> None:
    op.add_column(
        "builder_profiles",
        sa.Column("rating_sum", sa.Integer(), nullable=False, server_default="0"),
    )
    op.execute("UPDATE builder_profiles SET rating_sum = round(rating_avg * rating_count)")
    op.create_check_constraint(
        "rating_sum_range", "builder_profiles", "rating_sum BETWEEN rating_count AND 5 * rating_count"
    )
    op.drop_constraint(op.f("ck_builder_profiles_rating_avg_range"), "builder_profiles", type_="check")
    op.drop_column("builder_profiles", "rating_avg")
    op.add_column(
        "builder_profiles",
        sa.Column("rating_avg", sa.Numeric(3, 2), sa.Computed(RATING_AVG, persisted=True)),
    )


def downgrade() -> None:
    op.drop_column("builder_profiles", "rating_avg")
    op.add_column(
        "builder_profiles",
        sa.Column("rating_avg", sa.Numeric(3, 2), nullable=False, server_default="0"),
    )
    op.execute(
        "UPDATE builder_profiles SET rating_avg = "
        "CASE WHEN rating_count = 0 THEN 0 ELSE round(rating_sum::numeric / rating_count, 2) END"
    )
    op.create_check_constraint(
        "rating_avg_range", "builder_profiles", "rating_avg >= 0 AND rating_avg <= 5"
    )
    op.drop_constraint(op.f("ck_builder_profiles_rating_sum_range"), "builder_profiles", type_="check")
    op.drop_column("builder_profiles", "rating_sum")
