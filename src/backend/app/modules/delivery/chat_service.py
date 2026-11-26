"""The public hosted chat (feature 009, AF-79; contracts/delivery-api.md endpoints 6 to 9).

A visitor answer follows research R2 of specs/009-delivery-reviews:
1. checks, in the order of state-machines.md Section 7, in a short read unit;
2. the answer from `AgentRuntime` in LIVE mode, with no database transaction open;
3. one transaction that locks the deployment and the conversation, takes the platform lock
   (research R3), checks again everything that can change during inference, charges the client
   and stores both messages;
4. a refused answer is discarded (the transaction rolls back) and the reason for the client is
   recorded in its own short unit.
"""

import secrets
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents.service import AgentAnswer, AgentRuntime, AgentService, Turn
from app.modules.delivery import chat_repository, errors
from app.modules.delivery.models import Deployment, VisitorConversation, VisitorMessage
from app.modules.delivery.public_deps import find_conversation, find_deployment, hash_token
from app.modules.delivery.schemas import (
    VISITOR_MESSAGE_LIMIT,
    CitationOut,
    ConversationStartedOut,
    ConversationStartInput,
    PublicAgentOut,
    VisitorMessageOut,
)
from app.modules.wallet.service import UsageService
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError

HISTORY_TURNS = 10
EXCERPT_MAX_CHARS = 300


class _RefusedError(Exception):
    """A failed check: the error for the visitor and, for checks 4 to 6, the client's issue."""

    def __init__(self, error: AppError, issue: str | None = None) -> None:
        super().__init__(error.code)
        self.error = error
        self.issue = issue


@dataclass(frozen=True)
class _Prepared:
    deployment_id: UUID
    public_key: str
    version_id: UUID
    conversation_id: UUID
    price_cents: int
    history: list[Turn]


class VisitorChatService:
    def public_agent(self, db: Session, deployment: Deployment) -> PublicAgentOut:
        config = AgentService().get_latest_version(db, deployment.project_id).config
        refused = _failed_check(db, deployment, None, _price(), check_balance=True)
        return PublicAgentOut(
            name=config.name,
            description=config.description,
            welcome_message=deployment.welcome_message,
            available=refused is None,
        )

    def start(
        self, db: Session, deployment: Deployment, body: ConversationStartInput
    ) -> ConversationStartedOut:
        if deployment.status != "ACTIVE":
            raise errors.deployment_unavailable()
        if not _origin_allowed(deployment, body.channel, body.parent_origin):
            raise errors.deployment_origin_not_allowed()
        token = secrets.token_urlsafe(32)
        row = chat_repository.insert_conversation(
            db, deployment.id, hash_token(token), body.channel, body.parent_origin
        )
        return ConversationStartedOut(conversation_id=row.id, conversation_token=token)

    def history(self, db: Session, conversation: VisitorConversation) -> list[VisitorMessageOut]:
        return [_message_out(row) for row in chat_repository.list_messages(db, conversation.id)]

    def send(
        self, public_key: str, conversation_id: UUID, token: str | None, content: str
    ) -> VisitorMessageOut:
        """Answer one visitor question; raises the error of the first failed check."""
        prepared = self._check(public_key, conversation_id, token)
        answer = AgentRuntime().answer(None, prepared.version_id, prepared.history, content, "LIVE")
        return self._store(prepared, content, answer)

    # -------------------------------------------------------------- steps

    def _check(self, public_key: str, conversation_id: UUID, token: str | None) -> _Prepared:
        price = _price()
        refused: _RefusedError | None = None
        with session_scope() as db:
            deployment = find_deployment(db, public_key)
            conversation = find_conversation(db, deployment.id, conversation_id, token)
            refused = _failed_check(db, deployment, conversation, price, check_balance=True)
            prepared = _Prepared(
                deployment_id=deployment.id,
                public_key=deployment.public_key,
                version_id=deployment.agent_version_id,
                conversation_id=conversation.id,
                price_cents=price,
                history=_turns(chat_repository.list_messages(db, conversation.id)),
            )
        if refused is not None:
            _record_issue(prepared.deployment_id, refused.issue)
            raise refused.error
        return prepared

    def _store(self, prepared: _Prepared, content: str, answer: AgentAnswer) -> VisitorMessageOut:
        try:
            with session_scope() as db:
                deployment, conversation = _lock_rows(db, prepared)
                chat_repository.lock_platform_usage(db)
                refused = _failed_check(
                    db, deployment, conversation, prepared.price_cents, check_balance=False
                )
                if refused is not None:
                    raise refused
                _charge(db, deployment, prepared.price_cents)
                agent_row = _save_exchange(db, deployment, conversation, prepared, content, answer)
                return _message_out(agent_row)
        except _RefusedError as refused:
            _record_issue(prepared.deployment_id, refused.issue)
            raise refused.error from None


# ------------------------------------------------------------------ checks


def _failed_check(
    db: Session,
    deployment: Deployment,
    conversation: VisitorConversation | None,
    price_cents: int,
    check_balance: bool,
) -> _RefusedError | None:
    """The first failed check of state-machines.md Section 7, or None. Without a conversation
    (the agent card), the conversation checks are skipped."""
    if deployment.status != "ACTIVE":
        return _RefusedError(errors.deployment_unavailable())
    if conversation is not None:
        if not _origin_allowed(deployment, conversation.channel, conversation.parent_origin):
            return _RefusedError(errors.deployment_unavailable())
        if conversation.message_count >= VISITOR_MESSAGE_LIMIT:
            return _RefusedError(errors.conversation_message_limit())
    today = _today()
    if _answers_today(deployment, today) >= deployment.daily_message_limit:
        return _RefusedError(errors.deployment_unavailable(), "DAILY_LIMIT")
    if (
        chat_repository.platform_answers_today(db, today)
        >= get_settings().hosted_global_daily_limit
    ):
        return _RefusedError(errors.deployment_unavailable(), "GLOBAL_LIMIT")
    if check_balance and not UsageService().can_pay(db, deployment.client_id, price_cents):
        return _RefusedError(errors.deployment_unavailable(), "OUT_OF_CREDIT")
    return None


def _origin_allowed(deployment: Deployment, channel: str, parent_origin: str | None) -> bool:
    """`allowedOrigins` restricts only the widget; an empty list allows every website."""
    if channel != "WIDGET" or not deployment.allowed_origins:
        return True
    return parent_origin in deployment.allowed_origins


def _lock_rows(db: Session, prepared: _Prepared) -> tuple[Deployment, VisitorConversation]:
    """Lock the deployment, then the conversation (one order everywhere, so no deadlock)."""
    deployment = chat_repository.get_deployment(db, prepared.deployment_id, for_update=True)
    if deployment is None or deployment.public_key != prepared.public_key:
        raise _RefusedError(errors.deployment_not_found())
    conversation = chat_repository.get_conversation(db, prepared.conversation_id, for_update=True)
    if conversation is None:
        raise _RefusedError(errors.conversation_not_found())
    return deployment, conversation


def _charge(db: Session, deployment: Deployment, price_cents: int) -> None:
    try:
        UsageService().charge_answer(db, deployment.client_id, deployment.project_id, price_cents)
    except AppError as exc:
        if exc.code == "WALLET_INSUFFICIENT_BALANCE":
            raise _RefusedError(errors.deployment_unavailable(), "OUT_OF_CREDIT") from exc
        raise


def _record_issue(deployment_id: UUID, issue: str | None) -> None:
    if issue is None:
        return
    with session_scope() as db:
        chat_repository.set_last_issue(db, deployment_id, issue, datetime.now(UTC))


# ------------------------------------------------------------------ storing an answer


def _save_exchange(
    db: Session,
    deployment: Deployment,
    conversation: VisitorConversation,
    prepared: _Prepared,
    content: str,
    answer: AgentAnswer,
) -> VisitorMessage:
    asked_at = datetime.now(UTC)
    answered_at = asked_at + timedelta(microseconds=1)
    question = VisitorMessage(
        conversation_id=conversation.id, role="USER", content=content, created_at=asked_at
    )
    reply = VisitorMessage(
        conversation_id=conversation.id,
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
        actions=[{"actionKey": a.action_key, "ok": a.ok} for a in answer.actions],
        handoff=answer.handoff_key is not None,
        charged_cents=prepared.price_cents,
        prompt_tokens=answer.prompt_tokens,
        completion_tokens=answer.completion_tokens,
        created_at=answered_at,
    )
    chat_repository.add_messages(db, [question, reply])
    today = _today()
    if deployment.usage_date != today:
        deployment.answers_today = 0
        deployment.usage_date = today
    deployment.answers_today += 1
    deployment.total_answers += 1
    deployment.total_charged_cents += prepared.price_cents
    deployment.last_issue = None
    deployment.last_issue_at = None
    conversation.message_count += 1
    conversation.last_message_at = answered_at
    if reply.handoff:
        conversation.handoff_requested = True
    return reply


def _message_out(row: VisitorMessage) -> VisitorMessageOut:
    return VisitorMessageOut(
        id=row.id,
        role=row.role,
        content=row.content,
        citations=[CitationOut.model_validate(c) for c in row.citations or []],
        handoff=row.handoff,
        created_at=row.created_at,
    )


def _turns(rows: Sequence[VisitorMessage]) -> list[Turn]:
    """Question-answer pairs of the conversation, the last `HISTORY_TURNS`."""
    turns: list[Turn] = []
    question: str | None = None
    for row in rows:
        if row.role == "USER":
            question = row.content
        elif question is not None:
            turns.append(Turn(question, row.content))
            question = None
    return turns[-HISTORY_TURNS:]


def _answers_today(deployment: Deployment, today: date) -> int:
    return deployment.answers_today if deployment.usage_date == today else 0


def _price() -> int:
    return get_settings().hosted_answer_price_cents


def _today() -> date:
    return datetime.now(UTC).date()
