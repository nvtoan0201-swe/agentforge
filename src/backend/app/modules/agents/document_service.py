"""Project documents: upload, list, soft delete and background processing (state-machines.md,
Section 5). Used by `router.py` only; other modules use the interfaces in `service.py`."""

import hashlib
import logging
from datetime import UTC, datetime
from typing import BinaryIO
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.modules.agents import documents, repository, rules
from app.modules.agents.models import Document, DocumentChunk
from app.modules.agents.schemas import DocumentOut
from app.shared.ai import Embedder, get_embedder
from app.shared.auth import CurrentUser
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.storage import get_storage

logger = logging.getLogger(__name__)

PROCESSING = "PROCESSING"
READY = "READY"
FAILED = "FAILED"
EMBEDDING_BATCH_SIZE = 32


class DocumentService:
    def list_documents(self, db: Session, user: CurrentUser, project_id: UUID) -> list[DocumentOut]:
        project = rules.viewable_project(db, user, project_id)
        return rules.documents_out(db, repository.list_project_documents(db, project.id))

    def upload_document(
        self, db: Session, user: CurrentUser, project_id: UUID, file_name: str, file: BinaryIO
    ) -> DocumentOut:
        """Store the file and insert a PROCESSING row. The caller schedules `process_document`.

        The transaction is committed here, because the background task reads the row from its own
        session after the response is sent.
        """
        project = rules.viewable_project(db, user, project_id)
        rules.require_open(project)
        content_type = documents.content_type_for(file_name)
        if content_type is None:
            raise AppError("UNSUPPORTED_FILE_TYPE")
        content = _read_limited(file)
        rules.ensure_agent(db, project.id, for_update=True)  # serialises the document count
        rules.require_document_room(db, project.id, 1)
        safe_name = documents.sanitize_file_name(file_name)
        document_id = uuid4()
        storage_key = f"projects/{project.id}/{document_id}{_suffix(safe_name)}"
        row = Document(
            id=document_id,
            project_id=project.id,
            uploaded_by=user.id,
            file_name=safe_name,
            content_type=content_type,
            size_bytes=len(content),
            sha256=hashlib.sha256(content).hexdigest(),
            storage_key=storage_key,
            status=PROCESSING,
        )
        repository.add(db, row)
        get_storage().save(storage_key, content)
        db.commit()
        return rules.documents_out(db, [row])[0]

    def delete_document(
        self, db: Session, user: CurrentUser, project_id: UUID, document_id: UUID
    ) -> None:
        """Soft delete, so that submitted versions keep the file, and remove it from the draft."""
        project = rules.viewable_project(db, user, project_id)
        rules.require_open(project)
        agent = rules.ensure_agent(db, project.id, for_update=True)
        row = repository.get_document(db, document_id)
        if row is None or row.project_id != project.id or row.deleted_at is not None:
            raise AppError("NOT_FOUND")
        if user.role == "CLIENT" and row.uploaded_by != user.id:
            raise AppError("NOT_FOUND")
        row.deleted_at = datetime.now(UTC)
        config = rules.stored_config(agent.draft_config)
        agent.draft_config = rules.without_document(config, row.id).to_json()
        repository.save(db)


def process_document(document_id: UUID, embedder: Embedder | None = None) -> None:
    """Background task: extract text, split it into chunks, embed them, then READY or FAILED.

    The row stays locked while it is processed, so a second worker or the start-up resume skips it
    instead of embedding it again."""
    with session_scope() as db:
        row = repository.claim_document(db, document_id)
        if row is None or row.status != PROCESSING:
            return
        try:
            chunks = _embedded_chunks(row, embedder or get_embedder())
        except documents.UnreadableDocumentError as exc:
            logger.info("Document %s could not be read: %s", document_id, exc)
            row.status = FAILED
            return
        except Exception:
            logger.exception("Processing document %s failed", document_id)
            row.status = FAILED
            return
        repository.replace_chunks(db, row.id, chunks)
        row.status = READY
        logger.info("Document %s is ready with %d chunks", document_id, len(chunks))


def documents_left_processing() -> list[UUID]:
    """Documents a restart left PROCESSING: FastAPI background tasks do not survive the process.
    Read once at start-up; `process_document` skips a document another worker is processing."""
    with session_scope() as db:
        return repository.processing_document_ids(db)


def resume_processing(document_ids: list[UUID], embedder: Embedder | None = None) -> None:
    """Process the documents found by `documents_left_processing`, one after another."""
    for document_id in document_ids:
        process_document(document_id, embedder)
    logger.info("Resumed processing of %d documents", len(document_ids))


def _embedded_chunks(row: Document, embedder: Embedder) -> list[DocumentChunk]:
    content = get_storage().read(row.storage_key)
    texts = documents.split_into_chunks(documents.extract_text(content, row.content_type))
    vectors: list[list[float]] = []
    for start in range(0, len(texts), EMBEDDING_BATCH_SIZE):
        vectors.extend(embedder.embed(texts[start : start + EMBEDDING_BATCH_SIZE]))
    return [
        DocumentChunk(document_id=row.id, chunk_index=index, content=text, embedding=vector)
        for index, (text, vector) in enumerate(zip(texts, vectors, strict=True))
    ]


def _read_limited(file: BinaryIO) -> bytes:
    limit = get_settings().max_upload_mb * 1024 * 1024
    content = file.read(limit + 1)
    if len(content) > limit:
        raise AppError("FILE_TOO_LARGE")
    return content


def _suffix(file_name: str) -> str:
    dot = file_name.rfind(".")
    return file_name[dot:] if dot != -1 else ""
