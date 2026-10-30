"""Public interface of `agents` (modules.md, Section 5.4).

STUB - replaced by feature 006. Every project has one fixed submitted version with one document;
the runtime returns a fixed answer that cites that document.
"""

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import UUID

from sqlalchemy.orm import Session

RuntimeMode = Literal["TEST", "LIVE"]

STUB_DOCUMENT_ID = UUID("00000000-0000-4000-8000-000000000201")
STUB_DOCUMENT_TEXT = "Sunrise Clinic is open 8:00-17:00, Monday to Saturday."


@dataclass(frozen=True)
class AgentVersion:
    id: UUID
    project_id: UUID
    version_no: int
    config: dict[str, Any]  # AgentConfig (data-model.md, Section 5), typed by feature 006
    submitted_at: datetime


@dataclass(frozen=True)
class DocumentFile:
    file_name: str
    content: bytes


@dataclass(frozen=True)
class Chunk:
    document_id: UUID
    file_name: str
    chunk_index: int
    content: str


@dataclass(frozen=True)
class Citation:
    document_id: UUID
    file_name: str
    chunk_index: int
    excerpt: str


@dataclass(frozen=True)
class ActionUse:
    action_key: str
    response: Any  # mockResponse in TEST mode, the real response in LIVE mode
    ok: bool


@dataclass(frozen=True)
class Turn:
    question: str
    answer: str


@dataclass(frozen=True)
class AgentAnswer:
    content: str
    skill_key: str | None
    citations: list[Citation] = field(default_factory=list)
    actions: list[ActionUse] = field(default_factory=list)
    handoff_key: str | None = None


def _stub_config() -> dict[str, Any]:
    return {
        "schemaVersion": 1,
        "name": "Clinic Booking Assistant",
        "description": "Answers questions about opening hours.",
        "instructions": "You are a polite assistant for Sunrise Clinic.",
        "sampleAnswers": [],
        "documentIds": [str(STUB_DOCUMENT_ID)],
        "handoffRules": [],
        "apiActions": [],
        "skills": [],
    }


class AgentService:
    def get_latest_version(self, db: Session, project_id: UUID) -> AgentVersion:
        return self.get_version(db, project_id, 1)

    def get_version(self, db: Session, project_id: UUID, version_no: int) -> AgentVersion:
        return AgentVersion(
            id=uuid.uuid5(uuid.NAMESPACE_URL, f"agent-version/{project_id}/{version_no}"),
            project_id=project_id,
            version_no=version_no,
            config=_stub_config(),
            submitted_at=datetime(2026, 10, 23, tzinfo=UTC),
        )

    def get_document_files(self, db: Session, version_id: UUID) -> list[DocumentFile]:
        return [DocumentFile("opening-hours.txt", STUB_DOCUMENT_TEXT.encode())]


class KnowledgeService:
    def search(
        self, db: Session, version_id: UUID, query: str, skill_key: str | None, top_k: int = 8
    ) -> list[Chunk]:
        return [Chunk(STUB_DOCUMENT_ID, "opening-hours.txt", 0, STUB_DOCUMENT_TEXT)][:top_k]


class AgentRuntime:
    def answer(
        self, db: Session, version_id: UUID, history: list[Turn], question: str, mode: RuntimeMode
    ) -> AgentAnswer:
        citation = Citation(STUB_DOCUMENT_ID, "opening-hours.txt", 0, STUB_DOCUMENT_TEXT)
        return AgentAnswer(
            content="We are open 8:00-17:00, Monday to Saturday.",
            skill_key=None,
            citations=[citation],
        )
