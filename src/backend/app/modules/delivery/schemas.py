"""Pydantic request and response models of `delivery`, based on `app.shared.schemas.CamelModel`.

Field names follow the schemas of `openapi.yaml` (tags `delivery` and `public`).
"""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from app.shared.schemas import CamelModel

VISITOR_MESSAGE_LIMIT = 50

# ------------------------------------------------------------------ public hosted chat (AF-79)


class PublicAgentOut(CamelModel):
    """`PublicAgent`: `available` is false when the agent is paused, out of credit or over a daily
    limit; the reason is never given to visitors."""

    name: str
    description: str
    welcome_message: str
    available: bool


class ConversationStartInput(CamelModel):
    """`ConversationStart`."""

    channel: Literal["LINK", "WIDGET"]
    parent_origin: str | None = Field(default=None, max_length=300)


class ConversationStartedOut(CamelModel):
    """`ConversationStarted`."""

    conversation_id: UUID
    conversation_token: str
    message_limit: int = VISITOR_MESSAGE_LIMIT


class CitationOut(CamelModel):
    """`Citation`."""

    document_id: UUID
    file_name: str
    chunk_index: int
    excerpt: str = Field(max_length=300)


class VisitorMessageOut(CamelModel):
    """`VisitorMessage`: it has no `actions` field (research R16)."""

    id: UUID
    role: Literal["USER", "AGENT"]
    content: str
    citations: list[CitationOut]
    handoff: bool
    created_at: datetime


class VisitorMessageInput(CamelModel):
    content: str = Field(min_length=1, max_length=2000)
