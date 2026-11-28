"""SQLAlchemy queries on the tables of `agents` only."""

from collections.abc import Sequence
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, func, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.modules.agents.models import (
    Agent,
    AgentTemplate,
    AgentVersion,
    BuilderAiKey,
    Document,
    DocumentChunk,
    LibrarySkill,
)


def _locked[T](statement: Select[T], for_update: bool) -> Select[T]:
    if not for_update:
        return statement
    # Reload the attributes too: the row may already be in the session from an unlocked read.
    return statement.with_for_update().execution_options(populate_existing=True)


# ------------------------------------------------------------------ templates


def get_template(db: Session, template_id: UUID) -> AgentTemplate | None:
    return db.get(AgentTemplate, template_id)


def get_template_by_name(db: Session, name: str) -> AgentTemplate | None:
    return db.scalar(select(AgentTemplate).where(func.lower(AgentTemplate.name) == name.lower()))


def list_templates(db: Session, *, include_inactive: bool) -> list[AgentTemplate]:
    statement = select(AgentTemplate).order_by(AgentTemplate.name)
    if not include_inactive:
        statement = statement.where(AgentTemplate.is_active.is_(True))
    return list(db.scalars(statement))


# ------------------------------------------------------------------ builder AI keys


def get_ai_key(db: Session, builder_id: UUID) -> BuilderAiKey | None:
    return db.scalar(select(BuilderAiKey).where(BuilderAiKey.builder_id == builder_id))


def delete_ai_key(db: Session, row: BuilderAiKey) -> None:
    db.delete(row)
    db.flush()


# ------------------------------------------------------------------ agents and versions


def get_agent(db: Session, project_id: UUID, *, for_update: bool = False) -> Agent | None:
    statement = select(Agent).where(Agent.project_id == project_id)
    return db.scalar(_locked(statement, for_update))


def insert_agent_if_missing(db: Session, project_id: UUID, draft_config: dict[str, Any]) -> None:
    """Create the project's agent row; a concurrent insert of the same project is ignored."""
    statement = (
        insert(Agent)
        .values(id=uuid4(), project_id=project_id, draft_config=draft_config)
        .on_conflict_do_nothing(index_elements=[Agent.project_id])
    )
    db.execute(statement)


def list_versions(db: Session, agent_id: UUID) -> list[AgentVersion]:
    statement = (
        select(AgentVersion)
        .where(AgentVersion.agent_id == agent_id)
        .order_by(AgentVersion.version_no.desc())
    )
    return list(db.scalars(statement))


def get_version(
    db: Session, agent_id: UUID, version_no: int, *, for_update: bool = False
) -> AgentVersion | None:
    statement = select(AgentVersion).where(
        AgentVersion.agent_id == agent_id, AgentVersion.version_no == version_no
    )
    return db.scalar(_locked(statement, for_update))


def get_version_by_id(db: Session, version_id: UUID) -> AgentVersion | None:
    return db.get(AgentVersion, version_id)


def get_versions_by_ids(db: Session, version_ids: list[UUID]) -> list[AgentVersion]:
    if not version_ids:
        return []
    return list(db.scalars(select(AgentVersion).where(AgentVersion.id.in_(version_ids))))


def get_agent_by_id(db: Session, agent_id: UUID) -> Agent | None:
    return db.get(Agent, agent_id)


# ------------------------------------------------------------------ documents


def get_document(db: Session, document_id: UUID) -> Document | None:
    return db.get(Document, document_id)


def claim_document(db: Session, document_id: UUID) -> Document | None:
    """Lock the row for processing; None when it is missing or another session is processing it."""
    statement = (
        select(Document)
        .where(Document.id == document_id)
        .with_for_update(skip_locked=True)
        .execution_options(populate_existing=True)
    )
    return db.scalar(statement)


def processing_document_ids(db: Session) -> list[UUID]:
    statement = (
        select(Document.id).where(Document.status == "PROCESSING").order_by(Document.created_at)
    )
    return list(db.scalars(statement))


def list_project_documents(db: Session, project_id: UUID) -> list[Document]:
    statement = (
        select(Document)
        .where(Document.project_id == project_id, Document.deleted_at.is_(None))
        .order_by(Document.created_at, Document.id)
    )
    return list(db.scalars(statement))


def count_project_documents(db: Session, project_id: UUID) -> int:
    statement = select(func.count()).where(
        Document.project_id == project_id, Document.deleted_at.is_(None)
    )
    return db.scalar(statement) or 0


def get_documents(db: Session, document_ids: Sequence[UUID]) -> list[Document]:
    """Documents by ID, including soft-deleted ones (submitted versions keep their files)."""
    if not document_ids:
        return []
    return list(db.scalars(select(Document).where(Document.id.in_(document_ids))))


def list_skill_documents(db: Session, library_skill_ids: Sequence[UUID]) -> list[Document]:
    if not library_skill_ids:
        return []
    statement = (
        select(Document)
        .where(Document.library_skill_id.in_(library_skill_ids))
        .order_by(Document.created_at, Document.id)
    )
    return list(db.scalars(statement))


def add(db: Session, row: Any) -> None:
    db.add(row)
    db.flush()


def save(db: Session) -> None:
    db.flush()


def list_chunks(db: Session, document_id: UUID) -> list[DocumentChunk]:
    statement = (
        select(DocumentChunk)
        .where(DocumentChunk.document_id == document_id)
        .order_by(DocumentChunk.chunk_index)
    )
    return list(db.scalars(statement))


def replace_chunks(db: Session, document_id: UUID, chunks: list[DocumentChunk]) -> None:
    for chunk in list_chunks(db, document_id):
        db.delete(chunk)
    db.flush()
    db.add_all(chunks)
    db.flush()


def list_ready_chunks(db: Session, document_ids: Sequence[UUID]) -> list[tuple[DocumentChunk, str]]:
    """Every chunk of the given READY documents with its file name, by document and index."""
    if not document_ids:
        return []
    statement = (
        select(DocumentChunk, Document.file_name)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.document_id.in_(document_ids), Document.status == "READY")
        .order_by(DocumentChunk.document_id, DocumentChunk.chunk_index)
    )
    return [(chunk, file_name) for chunk, file_name in db.execute(statement)]


def search_chunks(
    db: Session, document_ids: Sequence[UUID], embedding: list[float], top_k: int
) -> list[tuple[DocumentChunk, str]]:
    """The `top_k` chunks closest to `embedding` by cosine distance, with their file names."""
    if not document_ids:
        return []
    # With the HNSW index, the document filter is applied after the index scan; an iterative scan
    # keeps reading the index until `top_k` rows of these documents are found (pgvector >= 0.8).
    db.execute(text("SET LOCAL hnsw.iterative_scan = strict_order"))
    statement = (
        select(DocumentChunk, Document.file_name)
        .join(Document, Document.id == DocumentChunk.document_id)
        .where(DocumentChunk.document_id.in_(document_ids), Document.status == "READY")
        .order_by(DocumentChunk.embedding.cosine_distance(embedding))
        .limit(top_k)
    )
    return [(chunk, file_name) for chunk, file_name in db.execute(statement)]


# ------------------------------------------------------------------ library skills


def get_library_skill(db: Session, skill_id: UUID) -> LibrarySkill | None:
    return db.get(LibrarySkill, skill_id)


def get_library_skill_by_name(db: Session, builder_id: UUID, name: str) -> LibrarySkill | None:
    statement = select(LibrarySkill).where(
        LibrarySkill.builder_id == builder_id, func.lower(LibrarySkill.name) == name.lower()
    )
    return db.scalar(statement)


def list_library_skills(db: Session, builder_id: UUID) -> list[LibrarySkill]:
    statement = (
        select(LibrarySkill)
        .where(LibrarySkill.builder_id == builder_id)
        .order_by(LibrarySkill.created_at.desc(), LibrarySkill.id)
    )
    return list(db.scalars(statement))


def delete(db: Session, row: Any) -> None:
    db.delete(row)
    db.flush()
