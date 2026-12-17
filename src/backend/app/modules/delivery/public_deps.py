"""Lookups of the public endpoints (auth-and-permissions.md, Section 4.1): a hosted agent by its
public key, and a visitor conversation by its ID and the token kept in the visitor's browser."""

import hashlib
import hmac
from typing import Annotated
from uuid import UUID

from fastapi import Depends, Header, Path
from sqlalchemy.orm import Session

from app.modules.delivery import chat_repository, errors, repository
from app.modules.delivery.models import Deployment, VisitorConversation
from app.shared.db import get_db


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def find_deployment(db: Session, public_key: str) -> Deployment:
    deployment = repository.get_deployment_by_public_key(db, public_key)
    if deployment is None:
        raise errors.deployment_not_found()
    return deployment


def find_conversation(
    db: Session,
    deployment_id: UUID,
    conversation_id: UUID,
    token: str | None,
    for_update: bool = False,
) -> VisitorConversation:
    """The conversation, only when it belongs to the deployment and the token matches."""
    row = chat_repository.get_conversation(db, conversation_id, for_update=for_update)
    if (
        row is None
        or row.deployment_id != deployment_id
        or not token
        or not hmac.compare_digest(row.token_hash, hash_token(token))
    ):
        raise errors.conversation_not_found()
    return row


def get_deployment_by_public_key(
    public_key: Annotated[str, Path(alias="publicKey")],
    db: Annotated[Session, Depends(get_db, scope="function")],
) -> Deployment:
    return find_deployment(db, public_key)


def get_visitor_conversation(
    conversation_id: Annotated[UUID, Path(alias="conversationId")],
    deployment: Annotated[Deployment, Depends(get_deployment_by_public_key)],
    db: Annotated[Session, Depends(get_db, scope="function")],
    token: Annotated[str | None, Header(alias="X-Conversation-Token")] = None,
) -> VisitorConversation:
    return find_conversation(db, deployment.id, conversation_id, token)
