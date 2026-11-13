"""SQLAlchemy models of the tables of `agents` (data-model.md, Section 3.4).

Columns that refer to users or projects (`created_by`, `project_id`, `uploaded_by`, `builder_id`)
have no foreign key yet, because those tables belong to features 002 and 005.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.shared.ai.protocol import EMBEDDING_DIMENSIONS
from app.shared.db import Base, CreatedAtMixin, TimestampsMixin, UuidPrimaryKeyMixin

MAX_DOCUMENT_BYTES = 10 * 1024 * 1024

CONTENT_TYPES = (
    "application/pdf",
    "text/plain",
    "text/markdown",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
)


class AgentTemplate(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "agent_templates"

    name: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    description: Mapped[str] = mapped_column(Text, nullable=False, server_default="")
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, server_default="true")
    created_by: Mapped[UUID] = mapped_column(nullable=False, index=True)

    __table_args__ = (CheckConstraint("char_length(name) BETWEEN 1 AND 80", name="name_length"),)


class Agent(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "agents"

    project_id: Mapped[UUID] = mapped_column(nullable=False, unique=True)
    template_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("agent_templates.id"), nullable=True, index=True
    )
    draft_config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    latest_version_no: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")


class AgentVersion(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "agent_versions"

    agent_id: Mapped[UUID] = mapped_column(ForeignKey("agents.id"), nullable=False)
    version_no: Mapped[int] = mapped_column(Integer, nullable=False)
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="SUBMITTED")
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        UniqueConstraint("agent_id", "version_no"),
        CheckConstraint("version_no >= 1", name="version_no_positive"),
        CheckConstraint("status IN ('SUBMITTED', 'CHANGES_REQUESTED', 'APPROVED')", name="status"),
    )


class LibrarySkill(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "library_skills"

    builder_id: Mapped[UUID] = mapped_column(nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    when_to_use: Mapped[str] = mapped_column(Text, nullable=False)
    config: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)

    __table_args__ = (
        UniqueConstraint("builder_id", "name"),
        CheckConstraint("char_length(name) BETWEEN 1 AND 80", name="name_length"),
    )


class BuilderAiKey(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    """A builder's own OpenAI-compatible provider for the agent preview (ADR-011). The key is
    stored encrypted with `shared/crypto.py`; only its last four characters are shown."""

    __tablename__ = "builder_ai_keys"

    builder_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"), nullable=False, unique=True)
    base_url: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    api_key_encrypted: Mapped[str] = mapped_column(Text, nullable=False)
    api_key_last4: Mapped[str] = mapped_column(Text, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "base_url LIKE 'https://%' AND char_length(base_url) <= 300", name="base_url_https"
        ),
        CheckConstraint("char_length(model) BETWEEN 1 AND 100", name="model_length"),
        CheckConstraint("char_length(api_key_last4) = 4", name="api_key_last4_length"),
    )


class Document(UuidPrimaryKeyMixin, TimestampsMixin, Base):
    __tablename__ = "documents"

    project_id: Mapped[UUID | None] = mapped_column(nullable=True, index=True)
    library_skill_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("library_skills.id", ondelete="CASCADE"), nullable=True, index=True
    )
    uploaded_by: Mapped[UUID] = mapped_column(nullable=False, index=True)
    file_name: Mapped[str] = mapped_column(Text, nullable=False)
    content_type: Mapped[str] = mapped_column(Text, nullable=False)
    size_bytes: Mapped[int] = mapped_column(BigInteger, nullable=False)
    sha256: Mapped[str] = mapped_column(Text, nullable=False)
    storage_key: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(Text, nullable=False, server_default="PROCESSING")
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        CheckConstraint("(project_id IS NULL) <> (library_skill_id IS NULL)", name="one_owner"),
        CheckConstraint("status IN ('PROCESSING', 'READY', 'FAILED')", name="status"),
        CheckConstraint(f"size_bytes BETWEEN 0 AND {MAX_DOCUMENT_BYTES}", name="size_bytes_limit"),
        CheckConstraint(
            "content_type IN (" + ", ".join(f"'{t}'" for t in CONTENT_TYPES) + ")",
            name="content_type",
        ),
    )


class DocumentChunk(UuidPrimaryKeyMixin, CreatedAtMixin, Base):
    __tablename__ = "document_chunks"

    document_id: Mapped[UUID] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(EMBEDDING_DIMENSIONS), nullable=False)

    __table_args__ = (
        UniqueConstraint("document_id", "chunk_index"),
        Index(
            "ix_document_chunks_embedding",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )
