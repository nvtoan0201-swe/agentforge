"""delivery: create deployments, conversations and reviews

Revision ID: 0012
Revises: 0011
Create Date: 2026-11-26 01:32:40.113325

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "0012"
down_revision: Union[str, Sequence[str], None] = "0011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "deployments",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("client_id", sa.Uuid(), nullable=False),
        sa.Column("agent_version_id", sa.Uuid(), nullable=False),
        sa.Column("public_key", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), server_default="ACTIVE", nullable=False),
        sa.Column(
            "welcome_message", sa.Text(), server_default="Hi! How can I help you?", nullable=False
        ),
        sa.Column(
            "allowed_origins", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False
        ),
        sa.Column("daily_message_limit", sa.Integer(), nullable=False),
        sa.Column("answers_today", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "usage_date",
            sa.Date(),
            server_default=sa.text("(now() AT TIME ZONE 'UTC')::date"),
            nullable=False,
        ),
        sa.Column("total_answers", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_charged_cents", sa.BigInteger(), server_default="0", nullable=False),
        sa.Column("last_issue", sa.Text(), nullable=True),
        sa.Column("last_issue_at", sa.DateTime(timezone=True), nullable=True),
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
            "last_issue IN ('OUT_OF_CREDIT','DAILY_LIMIT','GLOBAL_LIMIT')",
            name=op.f("ck_deployments_last_issue"),
        ),
        sa.CheckConstraint("status IN ('ACTIVE','PAUSED')", name=op.f("ck_deployments_status")),
        sa.CheckConstraint(
            "cardinality(allowed_origins) <= 10", name=op.f("ck_deployments_origins_count")
        ),
        sa.CheckConstraint(
            "char_length(welcome_message) BETWEEN 1 AND 300",
            name=op.f("ck_deployments_welcome_length"),
        ),
        sa.CheckConstraint(
            "daily_message_limit BETWEEN 1 AND 1000", name=op.f("ck_deployments_daily_limit")
        ),
        sa.ForeignKeyConstraint(
            ["agent_version_id"],
            ["agent_versions.id"],
            name=op.f("fk_deployments_agent_version_id_agent_versions"),
        ),
        sa.ForeignKeyConstraint(
            ["client_id"], ["users.id"], name=op.f("fk_deployments_client_id_users")
        ),
        sa.ForeignKeyConstraint(
            ["project_id"], ["projects.id"], name=op.f("fk_deployments_project_id_projects")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_deployments")),
        sa.UniqueConstraint("project_id", name=op.f("uq_deployments_project_id")),
        sa.UniqueConstraint("public_key", name=op.f("uq_deployments_public_key")),
    )
    op.create_index(
        op.f("ix_deployments_agent_version_id"), "deployments", ["agent_version_id"], unique=False
    )
    op.create_index(op.f("ix_deployments_client_id"), "deployments", ["client_id"], unique=False)
    op.create_table(
        "reviews",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("reviewer_id", sa.Uuid(), nullable=False),
        sa.Column("reviewee_id", sa.Uuid(), nullable=False),
        sa.Column("rating", sa.Integer(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("char_length(comment) <= 1000", name=op.f("ck_reviews_comment_length")),
        sa.CheckConstraint("rating BETWEEN 1 AND 5", name=op.f("ck_reviews_rating")),
        sa.ForeignKeyConstraint(
            ["project_id"], ["projects.id"], name=op.f("fk_reviews_project_id_projects")
        ),
        sa.ForeignKeyConstraint(
            ["reviewee_id"], ["users.id"], name=op.f("fk_reviews_reviewee_id_users")
        ),
        sa.ForeignKeyConstraint(
            ["reviewer_id"], ["users.id"], name=op.f("fk_reviews_reviewer_id_users")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_reviews")),
        sa.UniqueConstraint("project_id", "reviewer_id", name=op.f("uq_reviews_project_id")),
    )
    op.create_index(
        "ix_reviews_reviewee_created",
        "reviews",
        ["reviewee_id", sa.literal_column("created_at DESC")],
        unique=False,
    )
    op.create_index(op.f("ix_reviews_reviewer_id"), "reviews", ["reviewer_id"], unique=False)
    op.create_table(
        "visitor_conversations",
        sa.Column("deployment_id", sa.Uuid(), nullable=False),
        sa.Column("token_hash", sa.Text(), nullable=False),
        sa.Column("channel", sa.Text(), nullable=False),
        sa.Column("parent_origin", sa.Text(), nullable=True),
        sa.Column("message_count", sa.Integer(), server_default="0", nullable=False),
        sa.Column("handoff_requested", sa.Boolean(), server_default="false", nullable=False),
        sa.Column(
            "last_message_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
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
            "channel IN ('LINK','WIDGET')", name=op.f("ck_visitor_conversations_channel")
        ),
        sa.ForeignKeyConstraint(
            ["deployment_id"],
            ["deployments.id"],
            name=op.f("fk_visitor_conversations_deployment_id_deployments"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_visitor_conversations")),
        sa.UniqueConstraint("token_hash", name=op.f("uq_visitor_conversations_token_hash")),
    )
    op.create_index(
        "ix_visitor_conversations_deployment_last_message",
        "visitor_conversations",
        ["deployment_id", sa.literal_column("last_message_at DESC")],
        unique=False,
    )
    op.create_table(
        "visitor_messages",
        sa.Column("conversation_id", sa.Uuid(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("skill_key", sa.Text(), nullable=True),
        sa.Column(
            "citations",
            postgresql.JSONB(astext_type=sa.Text()),
            server_default="[]",
            nullable=False,
        ),
        sa.Column(
            "actions", postgresql.JSONB(astext_type=sa.Text()), server_default="[]", nullable=False
        ),
        sa.Column("handoff", sa.Boolean(), server_default="false", nullable=False),
        sa.Column("charged_cents", sa.BigInteger(), nullable=True),
        sa.Column("prompt_tokens", sa.Integer(), nullable=True),
        sa.Column("completion_tokens", sa.Integer(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("role IN ('USER','AGENT')", name=op.f("ck_visitor_messages_role")),
        sa.ForeignKeyConstraint(
            ["conversation_id"],
            ["visitor_conversations.id"],
            name=op.f("fk_visitor_messages_conversation_id_visitor_conversations"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_visitor_messages")),
    )
    op.create_index(
        "ix_visitor_messages_conversation_created",
        "visitor_messages",
        ["conversation_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("ix_visitor_messages_conversation_created", table_name="visitor_messages")
    op.drop_table("visitor_messages")
    op.drop_index(
        "ix_visitor_conversations_deployment_last_message", table_name="visitor_conversations"
    )
    op.drop_table("visitor_conversations")
    op.drop_index(op.f("ix_reviews_reviewer_id"), table_name="reviews")
    op.drop_index("ix_reviews_reviewee_created", table_name="reviews")
    op.drop_table("reviews")
    op.drop_index(op.f("ix_deployments_client_id"), table_name="deployments")
    op.drop_index(op.f("ix_deployments_agent_version_id"), table_name="deployments")
    op.drop_table("deployments")
