"""The builder's own AI provider key and the agent preview (architecture.md, ADR-011).

The preview answers questions on the builder's draft with the builder's own OpenAI-compatible
provider, so building an agent costs the platform nothing. The client's test chat and hosted agents
keep using the platform's key. Used by `router.py` only.
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents import errors, repository, rules
from app.modules.agents.models import BuilderAiKey
from app.modules.agents.schemas import (
    ActionUseOut,
    AiKeyInput,
    AiKeyOut,
    CitationOut,
    PreviewAnswerOut,
    PreviewInput,
)
from app.modules.agents.service import AgentAnswer, AgentRuntime, Turn
from app.shared.ai import ProviderCredentials, get_builder_chat_model
from app.shared.auth import CurrentUser
from app.shared.crypto import decrypt_secret, encrypt_secret
from app.shared.errors import AppError, ErrorDetail
from app.shared.net import UnsafeUrlError, require_public_https_url

KEY_HINT_PREFIX = "…"
EXCERPT_MAX_CHARS = 300


class AiKeyService:
    def get_key(self, db: Session, builder: CurrentUser) -> AiKeyOut | None:
        row = repository.get_ai_key(db, builder.id)
        return _key_out(row) if row else None

    def save_key(self, db: Session, builder: CurrentUser, body: AiKeyInput) -> AiKeyOut:
        try:
            require_public_https_url(body.base_url)
        except UnsafeUrlError as exc:
            raise AppError("VALIDATION_FAILED", details=[ErrorDetail("baseUrl", str(exc))]) from exc
        row = repository.get_ai_key(db, builder.id)
        if row is None and body.api_key is None:
            raise AppError(
                "VALIDATION_FAILED", details=[ErrorDetail("apiKey", "is required the first time")]
            )
        if row is None:
            row = BuilderAiKey(builder_id=builder.id)
        row.base_url = body.base_url
        row.model = body.model
        if body.api_key is not None:
            row.api_key_encrypted = encrypt_secret(body.api_key)
            row.api_key_last4 = body.api_key[-4:]
        repository.add(db, row)
        return _key_out(row)

    def delete_key(self, db: Session, builder: CurrentUser) -> None:
        row = repository.get_ai_key(db, builder.id)
        if row is not None:
            repository.delete_ai_key(db, row)

    def credentials(self, db: Session, builder_id: UUID) -> ProviderCredentials:
        """The builder's decrypted provider; the base URL is checked again before every use,
        because the address its host name points to may have changed."""
        row = repository.get_ai_key(db, builder_id)
        if row is None:
            raise errors.ai_key_missing()
        try:
            require_public_https_url(row.base_url)
        except UnsafeUrlError as exc:
            raise AppError(
                "AI_KEY_REJECTED",
                message=f"Your saved base URL {exc}. Update it in your settings.",
            ) from exc
        return ProviderCredentials(row.base_url, decrypt_secret(row.api_key_encrypted), row.model)


class PreviewService:
    def preview(
        self, db: Session, builder: CurrentUser, project_id: UUID, body: PreviewInput
    ) -> PreviewAnswerOut:
        project = rules.builder_project(db, builder, project_id)
        rules.require_editable(project)
        credentials = AiKeyService().credentials(db, builder.id)
        config = rules.stored_config(rules.ensure_agent(db, project.id).draft_config)
        answer = AgentRuntime().preview(
            db,
            config,
            [Turn(t.question, t.answer) for t in body.history],
            body.question,
            get_builder_chat_model(credentials),
        )
        return _preview_out(answer)


def _key_out(row: BuilderAiKey) -> AiKeyOut:
    return AiKeyOut(
        base_url=row.base_url,
        model=row.model,
        key_hint=f"{KEY_HINT_PREFIX}{row.api_key_last4}",
        updated_at=row.updated_at,
    )


def _preview_out(answer: AgentAnswer) -> PreviewAnswerOut:
    return PreviewAnswerOut(
        content=answer.content,
        skill_key=answer.skill_key,
        citations=[
            CitationOut(
                document_id=c.document_id,
                file_name=c.file_name,
                chunk_index=c.chunk_index,
                excerpt=c.excerpt[:EXCERPT_MAX_CHARS],
            )
            for c in answer.citations
        ],
        actions=[
            ActionUseOut(action_key=a.action_key, mock_response=a.response) for a in answer.actions
        ],
        handoff=answer.handoff_key is not None,
    )
