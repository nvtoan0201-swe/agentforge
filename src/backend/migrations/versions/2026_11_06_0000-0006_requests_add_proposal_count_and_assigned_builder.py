"""requests: add proposal count and assigned builder

Revision ID: 0006
Revises: 0005
Create Date: 2026-11-06 00:00:00

`requests` must not call `proposals` (modules.md, Section 4), so the request row stores the two
facts it needs from proposals: how many proposals it received and which builder was selected.
Existing rows are filled from `proposals` and `projects`.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "requests",
        sa.Column("proposal_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("requests", sa.Column("assigned_builder_id", sa.Uuid(), nullable=True))
    op.execute(
        """
        UPDATE requests SET proposal_count = counts.total
        FROM (
            SELECT request_id, count(*) AS total FROM proposals
            WHERE status <> 'WITHDRAWN' GROUP BY request_id
        ) AS counts
        WHERE requests.id = counts.request_id
        """
    )
    op.execute(
        """
        UPDATE requests SET assigned_builder_id = projects.builder_id
        FROM projects WHERE requests.id = projects.request_id AND requests.status = 'ASSIGNED'
        """
    )
    op.create_check_constraint("proposal_count_non_negative", "requests", "proposal_count >= 0")
    op.create_check_constraint(
        "assigned_builder",
        "requests",
        "(status = 'ASSIGNED') = (assigned_builder_id IS NOT NULL)",
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_requests_assigned_builder"), "requests", type_="check")
    op.drop_constraint(op.f("ck_requests_proposal_count_non_negative"), "requests", type_="check")
    op.drop_column("requests", "assigned_builder_id")
    op.drop_column("requests", "proposal_count")
