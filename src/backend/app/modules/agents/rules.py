"""Business rules shared by the services of `agents`: project access, configuration validation,
document references and document copies."""

import logging
from collections.abc import Iterable
from pathlib import PurePosixPath
from typing import Any, cast
from uuid import UUID, uuid4

from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.modules.accounts.service import UserService, UserSummary
from app.modules.agents import errors, repository
from app.modules.agents.config_schema import AgentConfig, empty_config
from app.modules.agents.models import Agent, Document, DocumentChunk
from app.modules.agents.schemas import DocumentOut, DocumentStatus, UserSummaryOut
from app.modules.proposals.service import ProjectService, ProjectSummary
from app.shared.auth import CurrentUser
from app.shared.errors import AppError, ErrorDetail
from app.shared.storage import get_storage

logger = logging.getLogger(__name__)

MAX_PROJECT_DOCUMENTS = 20
EDITABLE_PROJECT_STATUSES = ("IN_PROGRESS", "REVISION_REQUESTED")
CLOSED_PROJECT_STATUSES = ("APPROVED", "CANCELLED")
UNKNOWN_USER_NAME = "Unknown user"
READY = "READY"


# ------------------------------------------------------------------ project access


def viewable_project(db: Session, user: CurrentUser, project_id: UUID) -> ProjectSummary:
    """Members see their project; administrators see every project (auth-and-permissions.md)."""
    if user.role == "ADMIN":
        return ProjectService().get_project(db, project_id)
    return ProjectService().require_member(db, project_id, user.id)


def builder_project(db: Session, user: CurrentUser, project_id: UUID) -> ProjectSummary:
    """The project of which `user` is the builder; NOT_FOUND for anyone else."""
    project = ProjectService().require_member(db, project_id, user.id)
    if project.builder_id != user.id:
        raise AppError("NOT_FOUND")
    return project


def require_editable(project: ProjectSummary) -> None:
    if project.status not in EDITABLE_PROJECT_STATUSES:
        raise errors.project_invalid_state(
            "The agent can be changed only while the project is in progress or a revision "
            "was requested."
        )


def require_open(project: ProjectSummary) -> None:
    """Documents can change until the project is approved or cancelled."""
    if project.status in CLOSED_PROJECT_STATUSES:
        raise errors.project_invalid_state(
            "Documents cannot be changed after the project is approved or cancelled."
        )


def ensure_agent(db: Session, project_id: UUID, *, for_update: bool = False) -> Agent:
    """The project's agent row, created with an empty draft the first time it is needed."""
    agent = repository.get_agent(db, project_id, for_update=for_update)
    if agent is None:
        repository.insert_agent_if_missing(db, project_id, empty_config().to_json())
        agent = repository.get_agent(db, project_id, for_update=for_update)
    if agent is None:
        raise AppError("INTERNAL_ERROR")
    return agent


# ------------------------------------------------------------------ configuration


def parse_config(raw: Any, prefix: str = "config") -> AgentConfig:
    try:
        return AgentConfig.model_validate(raw)
    except ValidationError as exc:
        raise errors.config_invalid_from(exc, prefix) from exc


def stored_config(raw: dict[str, Any]) -> AgentConfig:
    """A configuration read back from `jsonb`; it was validated before it was written."""
    try:
        return AgentConfig.model_validate(raw)
    except ValidationError as exc:
        logger.error("Stored agent configuration is invalid")
        raise AppError("INTERNAL_ERROR") from exc


def require_complete(config: AgentConfig) -> None:
    """The extra rules of a submitted version (data-model.md, Section 5)."""
    if not config.instructions:
        raise errors.config_invalid(
            [ErrorDetail("config.instructions", "must not be empty when the version is submitted")]
        )


def require_no_documents(config: AgentConfig) -> None:
    """Templates are shared by every project, so they cannot point at a project's documents."""
    details = [
        ErrorDetail(path, "templates cannot reference documents")
        for path, _ in document_references(config)
    ]
    if details:
        raise errors.config_invalid(details)


def document_references(config: AgentConfig) -> list[tuple[str, UUID]]:
    """(field path, document ID) of every document the configuration references."""
    references = [(f"config.documentIds[{i}]", d) for i, d in enumerate(config.document_ids)]
    for s, skill in enumerate(config.skills):
        references += [
            (f"config.skills[{s}].documentIds[{i}]", d) for i, d in enumerate(skill.document_ids)
        ]
    return references


def check_document_references(
    db: Session, project_id: UUID, config: AgentConfig, *, require_ready: bool
) -> None:
    """Every referenced document must be a live document of the project, and READY on submit."""
    references = document_references(config)
    documents = {d.id: d for d in repository.get_documents(db, [ref for _, ref in references])}
    unknown = [
        ErrorDetail(path, "is not a document of this project")
        for path, document_id in references
        if not _is_live_project_document(documents.get(document_id), project_id)
    ]
    if unknown:
        raise errors.config_invalid(unknown)
    if require_ready and any(documents[ref].status != READY for _, ref in references):
        raise errors.document_not_ready()


def without_document(config: AgentConfig, document_id: UUID) -> AgentConfig:
    """The configuration with `document_id` removed from the agent and from every skill."""
    data = config.to_json()
    data["documentIds"] = [d for d in data["documentIds"] if d != str(document_id)]
    for skill in data["skills"]:
        skill["documentIds"] = [d for d in skill["documentIds"] if d != str(document_id)]
    return AgentConfig.model_validate(data)


def _is_live_project_document(document: Document | None, project_id: UUID) -> bool:
    return (
        document is not None and document.project_id == project_id and document.deleted_at is None
    )


# ------------------------------------------------------------------ documents


def require_document_room(db: Session, project_id: UUID, adding: int) -> None:
    if repository.count_project_documents(db, project_id) + adding > MAX_PROJECT_DOCUMENTS:
        raise errors.document_limit()


def copy_document(
    db: Session,
    source: Document,
    *,
    uploaded_by: UUID,
    project_id: UUID | None = None,
    library_skill_id: UUID | None = None,
) -> Document:
    """Copy a READY document with its file and chunks to a project or a library skill."""
    storage = get_storage()
    copy_id = uuid4()
    owner = f"projects/{project_id}" if project_id else f"skills/{library_skill_id}"
    storage_key = f"{owner}/{copy_id}{PurePosixPath(source.storage_key).suffix}"
    storage.save(storage_key, storage.read(source.storage_key))
    copy = Document(
        id=copy_id,
        project_id=project_id,
        library_skill_id=library_skill_id,
        uploaded_by=uploaded_by,
        file_name=source.file_name,
        content_type=source.content_type,
        size_bytes=source.size_bytes,
        sha256=source.sha256,
        storage_key=storage_key,
        status=source.status,
    )
    repository.add(db, copy)
    chunks = [
        DocumentChunk(
            document_id=copy_id,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            embedding=list(chunk.embedding),
        )
        for chunk in repository.list_chunks(db, source.id)
    ]
    repository.replace_chunks(db, copy_id, chunks)
    return copy


def documents_out(db: Session, documents: Iterable[Document]) -> list[DocumentOut]:
    rows = list(documents)
    users = UserService().get_users(db, list(dict.fromkeys(row.uploaded_by for row in rows)))
    return [_document_out(row, users.get(row.uploaded_by)) for row in rows]


def _document_out(row: Document, uploader: UserSummary | None) -> DocumentOut:
    if uploader is None:
        logger.warning("Document %s has an unknown uploader %s", row.id, row.uploaded_by)
        uploader = UserSummary(row.uploaded_by, UNKNOWN_USER_NAME, "CLIENT", "ACTIVE")
    return DocumentOut(
        id=row.id,
        file_name=row.file_name,
        content_type=row.content_type,
        size_bytes=row.size_bytes,
        status=cast(DocumentStatus, row.status),
        uploaded_by=UserSummaryOut(
            id=uploader.id, display_name=uploader.display_name, role=uploader.role
        ),
        created_at=row.created_at,
    )
