"""fix doubled check constraint names

Revision ID: 0007
Revises: 0006
Create Date: 2026-11-06 00:01:00

Migrations 0002 and 0004 passed full names such as `ck_users_role` to `CheckConstraint`, and the
naming convention of `Base.metadata` added the `ck_<table>_` prefix a second time
(`ck_users_ck_users_role`). This renames them to the names the models produce.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0007"
down_revision: str | None = "0006"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

# (table, name in the database, name produced by the model)
RENAMES = [
    ("requests", "ck_requests_ck_requests_status", "ck_requests_status"),
    ("requests", "ck_requests_ck_requests_budget_positive", "ck_requests_budget_positive"),
    (
        "requests",
        "ck_requests_ck_requests_description_length",
        "ck_requests_description_length",
    ),
    ("requests", "ck_requests_ck_requests_title_length", "ck_requests_title_length"),
    ("users", "ck_users_ck_users_email_lowercase", "ck_users_email_lowercase"),
    ("users", "ck_users_ck_users_display_name_length", "ck_users_display_name_length"),
    ("users", "ck_users_ck_users_role", "ck_users_role"),
    ("users", "ck_users_ck_users_status", "ck_users_status"),
    (
        "users",
        "ck_users_ck_users_failed_login_count_nonnegative",
        "ck_users_failed_login_count_nonnegative",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_headline_length",
        "ck_builder_profiles_headline_length",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_bio_length",
        "ck_builder_profiles_bio_length",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_skills_count",
        "ck_builder_profiles_skills_count",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_approval_status",
        "ck_builder_profiles_approval_status",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_rating_avg_range",
        "ck_builder_profiles_rating_avg_range",
    ),
    (
        "builder_profiles",
        "ck_builder_profiles_ck_builder_profiles_rating_count_no_95d6",
        "ck_builder_profiles_rating_count_nonnegative",
    ),
]


def _rename(table: str, old: str, new: str) -> None:
    op.execute(f'ALTER TABLE "{table}" RENAME CONSTRAINT "{old}" TO "{new}"')


def upgrade() -> None:
    for table, old, new in RENAMES:
        _rename(table, old, new)


def downgrade() -> None:
    for table, old, new in RENAMES:
        _rename(table, new, old)
