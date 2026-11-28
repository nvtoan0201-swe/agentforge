"""Business logic of `testchat` (feature 008).

`testchat` exposes no interface to other modules (modules.md, Section 5), so nothing here may be
imported by another module.

Sending a question follows research R2 of specs/008-test-chat-approval:
1. a short read unit checks access and the session, and takes a plain copy of the history;
2. `AgentRuntime` answers in TEST mode with no database transaction open;
3. one transaction locks the session, checks again what can change during inference, and stores
   both messages with the new count. When the model fails, nothing is stored.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents.service import AgentAnswer, AgentRuntime, AgentService, Turn
from app.modules.proposals.schemas import ProjectOut
from app.modules.proposals.service import ProjectService, ProjectSummary, conflict
from app.modules.testchat import errors, repository
from app.modules.testchat.models import ChatMessage, ChatSession, ProjectNote
from app.modules.testchat.schemas import (
    MESSAGE_LIMIT,
    ActionUseOut,
    ChatMessageOut,
    ChatSessionOut,
    CitationOut,
    ProjectNoteOut,
)
from app.shared.auth import CurrentUser
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.pagination import Page, PageParams

EXCERPT_MAX_CHARS = 300


@dataclass(frozen=True)
class _Prepared:
    project_id: UUID
    session_id: UUID
    version_id: UUID
    history: list[Turn]


class ChatService:
    def list_sessions(
        self, db: Session, user: CurrentUser, project_id: UUID
    ) -> list[ChatSessionOut]:
        _client_project(db, user, project_id)
        rows = repository.list_sessions(db, project_id)
        numbers = AgentService().get_version_numbers(
            db, list({row.agent_version_id for row in rows})
        )
        return [_session_out(row, numbers[row.agent_version_id]) for row in rows]

    def open_session(self, db: Session, user: CurrentUser, project_id: UUID) -> ChatSessionOut:
        """Under the project lock, so that no submission or closure runs in between and leaves
        an OPEN session on an old version (research R1)."""
        project = _client_project(db, user, project_id, lock=True)
        if project.status != "SUBMITTED":
            raise _invalid_state()
        version = AgentService().get_latest_version(db, project_id)
        row = repository.insert_session(db, project_id, version.id, user.id)
        return _session_out(row, version.version_no)

    def list_messages(
        self, db: Session, user: CurrentUser, project_id: UUID, session_id: UUID
    ) -> list[ChatMessageOut]:
        _client_project(db, user, project_id)
        session = _session(db, project_id, session_id)
        return [_message_out(row) for row in repository.list_messages(db, session.id)]

    def send(
        self, user: CurrentUser, project_id: UUID, session_id: UUID, content: str
    ) -> ChatMessageOut:
        """Answer one question; raises the first failed check or the model's error."""
        prepared = self._prepare(user, project_id, session_id)
        answer = AgentRuntime().answer(None, prepared.version_id, prepared.history, content, "TEST")
        return self._store(prepared, content, answer)

    def _prepare(self, user: CurrentUser, project_id: UUID, session_id: UUID) -> _Prepared:
        with session_scope() as db:
            _client_project(db, user, project_id)
            session = _session(db, project_id, session_id)
            _require_open(session)
            return _Prepared(
                project_id=project_id,
                session_id=session.id,
                version_id=session.agent_version_id,
                history=_turns(repository.list_messages(db, session.id)),
            )

    def _store(self, prepared: _Prepared, content: str, answer: AgentAnswer) -> ChatMessageOut:
        with session_scope() as db:
            session = _session(db, prepared.project_id, prepared.session_id, for_update=True)
            _require_open(session)
            reply = _save_exchange(db, session, content, answer)
            return _message_out(reply)


class DecisionService:
    """Approve and request changes: the transitions belong to `ProjectService`."""

    def approve(self, db: Session, user: CurrentUser, project_id: UUID) -> ProjectOut:
        _client_project(db, user, project_id)
        ProjectService().approve(db, project_id)
        return ProjectService().detail(db, project_id, user)

    def request_changes(
        self, db: Session, user: CurrentUser, project_id: UUID, feedback: str
    ) -> ProjectOut:
        """The transition and the feedback note are stored in the caller's one transaction."""
        _client_project(db, user, project_id)
        ProjectService().request_changes(db, project_id)
        repository.insert_note(db, project_id, user.id, feedback)
        return ProjectService().detail(db, project_id, user)


class NoteService:
    def list_notes(
        self, db: Session, user: CurrentUser, project_id: UUID, page: PageParams
    ) -> Page[ProjectNoteOut]:
        """Members and administrators (`ProjectService.detail` checks both)."""
        project = ProjectService().detail(db, project_id, user)
        rows, total = repository.list_notes(db, project_id, page.offset, page.page_size)
        return Page.build([_note_out(row, project) for row in rows], total, page)

    def add_note(
        self, db: Session, user: CurrentUser, project_id: UUID, content: str
    ) -> ProjectNoteOut:
        ProjectService().require_member(db, project_id, user.id)
        row = repository.insert_note(db, project_id, user.id, content)
        return _note_out(row, ProjectService().detail(db, project_id, user))


# ------------------------------------------------------------------ checks


def _client_project(
    db: Session, user: CurrentUser, project_id: UUID, *, lock: bool = False
) -> ProjectSummary:
    """The project when `user` is its client; NOT_FOUND for anyone else (FR-001)."""
    project = ProjectService().get_project(db, project_id, lock=lock)
    if project.client_id != user.id:
        raise AppError("NOT_FOUND")
    return project


def _session(
    db: Session, project_id: UUID, session_id: UUID, *, for_update: bool = False
) -> ChatSession:
    row = repository.get_session(db, project_id, session_id, for_update=for_update)
    if row is None:
        raise AppError("NOT_FOUND")
    return row


def _require_open(session: ChatSession) -> None:
    if session.status != "OPEN":
        raise errors.session_closed()
    if session.message_count >= MESSAGE_LIMIT:
        raise errors.message_limit()


def _invalid_state() -> AppError:
    return conflict(
        "PROJECT_INVALID_STATE", "Test chat is available only while a version waits for review."
    )


# ------------------------------------------------------------------ storing and output


def _save_exchange(
    db: Session, session: ChatSession, content: str, answer: AgentAnswer
) -> ChatMessage:
    """The question and the answer of one exchange, timed after the session lock (research R4)."""
    asked_at = datetime.now(UTC)
    question = ChatMessage(session_id=session.id, role="USER", content=content, created_at=asked_at)
    reply = ChatMessage(
        session_id=session.id,
        role="AGENT",
        content=answer.content,
        skill_key=answer.skill_key,
        citations=[
            {
                "documentId": str(c.document_id),
                "fileName": c.file_name,
                "chunkIndex": c.chunk_index,
                "excerpt": c.excerpt[:EXCERPT_MAX_CHARS],
            }
            for c in answer.citations
        ],
        actions=[{"actionKey": a.action_key, "mockResponse": a.response} for a in answer.actions],
        handoff=answer.handoff_key is not None,
        created_at=asked_at + timedelta(microseconds=1),
    )
    repository.add_messages(db, [question, reply])
    session.message_count += 1
    return reply


def _turns(rows: Sequence[ChatMessage]) -> list[Turn]:
    """Question-answer pairs in order; the runtime keeps the last ten."""
    turns: list[Turn] = []
    question: str | None = None
    for row in rows:
        if row.role == "USER":
            question = row.content
        elif question is not None:
            turns.append(Turn(question, row.content))
            question = None
    return turns


def _session_out(row: ChatSession, version_no: int) -> ChatSessionOut:
    return ChatSessionOut(
        id=row.id,
        project_id=row.project_id,
        version_no=version_no,
        status=row.status,
        message_count=row.message_count,
        created_at=row.created_at,
    )


def _message_out(row: ChatMessage) -> ChatMessageOut:
    return ChatMessageOut(
        id=row.id,
        role=row.role,
        content=row.content,
        skill_key=row.skill_key,
        citations=[CitationOut.model_validate(c) for c in row.citations or []],
        actions=[ActionUseOut.model_validate(a) for a in row.actions or []],
        handoff=row.handoff,
        created_at=row.created_at,
    )


def _note_out(row: ProjectNote, project: ProjectOut) -> ProjectNoteOut:
    """Only the project's client and builder can write notes, so the author is one of them."""
    author = project.client if row.author_id == project.client.id else project.builder
    return ProjectNoteOut(id=row.id, author=author, content=row.content, created_at=row.created_at)
