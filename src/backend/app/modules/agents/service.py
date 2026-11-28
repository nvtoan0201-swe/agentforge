"""Public interface of `agents` (modules.md, Section 5.4).

`AgentRuntime` answers one question with one submitted version, using `shared/ai/agent_core.py`
for the steps, prompt and JSON protocol of architecture.md, Section 5.1. `TEST` mode returns each
action's mock response; `LIVE` mode (hosted agents, feature 009) calls each action's URL through
`shared/net.py` with no database transaction open during model and action calls.
"""

import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents import errors, repository, rules
from app.modules.agents.config_schema import AgentConfig
from app.modules.agents.models import AgentVersion as AgentVersionRow
from app.shared.ai import ChatModel, Embedder, agent_core, get_chat_model, get_embedder
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.net import ActionCallError, call_action
from app.shared.storage import get_storage

logger = logging.getLogger(__name__)

RuntimeMode = Literal["TEST", "LIVE"]


@dataclass(frozen=True)
class AgentVersion:
    id: UUID
    project_id: UUID
    version_no: int
    config: AgentConfig  # validated JSON, data-model.md, Section 5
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
class IndexedChunk:
    document_id: UUID
    file_name: str
    chunk_index: int
    content: str
    embedding: list[float]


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
    # Summed over every model call of the answer; None when the provider reports no usage.
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


# (question, skill key) -> the closest chunks of the agent's and the selected skill's documents
SearchChunks = Callable[[str, str | None], list[Chunk]]


class AgentService:
    def get_latest_version(self, db: Session, project_id: UUID) -> AgentVersion:
        agent = repository.get_agent(db, project_id)
        if agent is None or agent.latest_version_no == 0:
            raise errors.no_version()
        return self.get_version(db, project_id, agent.latest_version_no)

    def get_version(self, db: Session, project_id: UUID, version_no: int) -> AgentVersion:
        agent = repository.get_agent(db, project_id)
        row = repository.get_version(db, agent.id, version_no) if agent else None
        if row is None:
            raise AppError("NOT_FOUND")
        return _version(project_id, row)

    def get_version_numbers(self, db: Session, version_ids: list[UUID]) -> dict[UUID, int]:
        """The version number of each version ID; unknown IDs are left out."""
        return {row.id: row.version_no for row in repository.get_versions_by_ids(db, version_ids)}

    def get_document_files(self, db: Session, version_id: UUID) -> list[DocumentFile]:
        """The original files of every document the version references, for the package."""
        config = _version_config(db, version_id)
        storage = get_storage()
        rows = {row.id: row for row in repository.get_documents(db, config.all_document_ids())}
        return [
            DocumentFile(rows[d].file_name, storage.read(rows[d].storage_key))
            for d in config.all_document_ids()
            if d in rows
        ]

    def get_knowledge_chunks(self, db: Session, version_id: UUID) -> list[IndexedChunk]:
        """Every chunk of the documents the version references, with its embedding, in the order
        of the version's documents; for `knowledge/index.json` of the package."""
        document_ids = _version_config(db, version_id).all_document_ids()
        order = {document_id: position for position, document_id in enumerate(document_ids)}
        rows = repository.list_ready_chunks(db, document_ids)
        rows.sort(key=lambda row: (order[row[0].document_id], row[0].chunk_index))
        return [
            IndexedChunk(
                chunk.document_id,
                file_name,
                chunk.chunk_index,
                chunk.content,
                [float(value) for value in chunk.embedding],
            )
            for chunk, file_name in rows
        ]


class KnowledgeService:
    def __init__(self, embedder: Embedder | None = None) -> None:
        self._embedder = embedder

    def search(
        self, db: Session, version_id: UUID, query: str, skill_key: str | None, top_k: int = 8
    ) -> list[Chunk]:
        """The `top_k` chunks closest to `query` among the documents of the agent and of the
        selected skill, closest first."""
        return self.search_config(db, _version_config(db, version_id), query, skill_key, top_k)

    def search_config(
        self, db: Session, config: AgentConfig, query: str, skill_key: str | None, top_k: int = 8
    ) -> list[Chunk]:
        """`search` on a configuration that is not a submitted version (the builder's draft)."""
        document_ids = list(config.document_ids)
        skill = next((s for s in config.skills if s.key == skill_key), None)
        if skill is not None:
            document_ids += skill.document_ids
        if not document_ids:
            return []
        [embedding] = (self._embedder or get_embedder()).embed([query])
        rows = repository.search_chunks(db, list(dict.fromkeys(document_ids)), embedding, top_k)
        return [
            Chunk(chunk.document_id, file_name, chunk.chunk_index, chunk.content)
            for chunk, file_name in rows
        ]


class AgentRuntime:
    def __init__(
        self, chat_model: ChatModel | None = None, knowledge: KnowledgeService | None = None
    ) -> None:
        self._chat_model = chat_model
        self._knowledge = knowledge or KnowledgeService()

    def answer(
        self,
        db: Session | None,
        version_id: UUID,
        history: list[Turn],
        question: str,
        mode: RuntimeMode,
    ) -> AgentAnswer:
        """Raises AI_PROVIDER_ERROR or AI_PROVIDER_TIMEOUT when the model fails.

        TEST mode returns each action's mock response; LIVE mode (hosted agents) calls each
        action's URL through `shared/net.py`. With a `db`, TEST mode reads through the caller's
        session. Without one (always in LIVE mode), the configuration and each document search
        are read in their own short unit, so no transaction is open while the model or a live
        action runs (research R2 and R4 of specs/009-delivery-reviews, R2 of
        specs/008-test-chat-approval).
        """
        chat_model = self._chat_model or get_chat_model()
        if mode == "LIVE" or db is None:
            with session_scope() as session:
                short_config = _version_config(session, version_id)
            return self._answer(
                short_config,
                history,
                question,
                chat_model,
                self._short_search(short_config),
                _live_action if mode == "LIVE" else _mock_action,
            )
        config = _version_config(db, version_id)
        return self._answer(
            config, history, question, chat_model, self._search_in(db, config), _mock_action
        )

    def preview(
        self,
        db: Session,
        config: AgentConfig,
        history: list[Turn],
        question: str,
        chat_model: ChatModel,
    ) -> AgentAnswer:
        """The builder's preview of the draft on the builder's own model (ADR-011). Actions return
        their mock responses, as in TEST mode."""
        return self._answer(
            config, history, question, chat_model, self._search_in(db, config), _mock_action
        )

    def _search_in(self, db: Session, config: AgentConfig) -> SearchChunks:
        def search(query: str, skill_key: str | None) -> list[Chunk]:
            return self._knowledge.search_config(
                db, config, query, skill_key, agent_core.TOP_K_CHUNKS
            )

        return search

    def _short_search(self, config: AgentConfig) -> SearchChunks:
        """Each search in its own unit, closed before the next model call."""

        def search(query: str, skill_key: str | None) -> list[Chunk]:
            with session_scope() as session:
                return self._knowledge.search_config(
                    session, config, query, skill_key, agent_core.TOP_K_CHUNKS
                )

        return search

    def _answer(
        self,
        config: AgentConfig,
        history: list[Turn],
        question: str,
        chat_model: ChatModel,
        search_chunks: SearchChunks,
        execute_action: agent_core.ExecuteAction,
    ) -> AgentAnswer:
        found: dict[str, Chunk] = {}

        def search(query: str, skill_key: str | None) -> list[agent_core.KnowledgeChunk]:
            chunks = search_chunks(query, skill_key)
            found.clear()
            found.update({f"K{i}": chunk for i, chunk in enumerate(chunks, start=1)})
            return [agent_core.KnowledgeChunk(label, c.content) for label, c in found.items()]

        try:
            reply = agent_core.answer_question(
                chat_model,
                config.to_json(),
                [agent_core.ConversationTurn(t.question, t.answer) for t in history],
                question,
                search,
                execute_action,
            )
        except agent_core.AgentProtocolError as exc:
            logger.warning("The model broke the agent protocol: %s", exc)
            raise AppError("AI_PROVIDER_ERROR") from exc
        return _agent_answer(reply, found)


def _mock_action(action: dict[str, Any], parameters: dict[str, Any]) -> agent_core.ActionOutcome:
    """TEST mode: return the configured mock response; no HTTP call is sent."""
    return agent_core.ActionOutcome(action["key"], action.get("mockResponse"), ok=True)


def _live_action(action: dict[str, Any], parameters: dict[str, Any]) -> agent_core.ActionOutcome:
    """LIVE mode: call the configured URL through `shared/net.py`. A refused or failed call is
    reported to the model as unavailable, never raised (modules.md, Section 5.4)."""
    try:
        response = call_action(action["method"], action["url"], parameters)
    except ActionCallError as exc:
        logger.warning("Live action %s failed: %s", action["key"], exc)
        return agent_core.ActionOutcome(action["key"], {"error": "unavailable"}, ok=False)
    return agent_core.ActionOutcome(action["key"], response, ok=True)


def _agent_answer(reply: agent_core.AgentReply, chunks: dict[str, Chunk]) -> AgentAnswer:
    citations = [
        Citation(c.document_id, c.file_name, c.chunk_index, c.content)
        for c in (chunks[label] for label in reply.used_chunks if label in chunks)
    ]
    return AgentAnswer(
        content=reply.answer,
        skill_key=reply.skill_key,
        citations=citations,
        actions=[ActionUse(a.action_key, a.response, a.ok) for a in reply.actions],
        handoff_key=reply.handoff_key,
        prompt_tokens=reply.prompt_tokens,
        completion_tokens=reply.completion_tokens,
    )


def _version_config(db: Session, version_id: UUID) -> AgentConfig:
    row = repository.get_version_by_id(db, version_id)
    if row is None:
        raise AppError("NOT_FOUND")
    return rules.stored_config(row.config)


def _version(project_id: UUID, row: AgentVersionRow) -> AgentVersion:
    return AgentVersion(
        id=row.id,
        project_id=project_id,
        version_no=row.version_no,
        config=rules.stored_config(row.config),
        submitted_at=row.submitted_at,
    )
