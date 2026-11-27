"""Pydantic request and response models of `delivery`, based on `app.shared.schemas.CamelModel`.

Field names follow the schemas of `openapi.yaml` (tags `delivery` and `public`).
"""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, field_validator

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


type Status = Literal["ACTIVE", "PAUSED"]
type Issue = Literal["OUT_OF_CREDIT", "DAILY_LIMIT", "GLOBAL_LIMIT"]
type Origin = Annotated[str, Field(pattern=r"^https://[a-z0-9.-]+(:[0-9]+)?$")]


class DeploymentOut(CamelModel):
    id: UUID
    project_id: UUID
    version_no: int
    public_key: str
    status: Status
    chat_url: str
    widget_snippet: str
    welcome_message: str
    allowed_origins: list[str]
    daily_message_limit: int
    answers_today: int
    total_answers: int
    total_charged_cents: int
    answer_price_cents: int
    last_issue: Issue | None
    last_issue_at: datetime | None
    created_at: datetime


class DeploymentUpdate(CamelModel):
    status: Status | None = None
    welcome_message: str | None = Field(default=None, min_length=1, max_length=300)
    allowed_origins: list[Origin] | None = Field(default=None, max_length=10)
    daily_message_limit: int | None = Field(default=None, ge=1, le=1000, strict=True)

    @field_validator("*", mode="before")
    @classmethod
    def reject_explicit_null(cls, value: object) -> object:
        if value is None:
            raise ValueError("Omit the field to keep its current value.")
        return value


class VisitorConversationOut(CamelModel):
    id: UUID
    channel: Literal["LINK", "WIDGET"]
    parent_origin: str | None
    message_count: int
    handoff_requested: bool
    created_at: datetime
    last_message_at: datetime


class ReviewInput(CamelModel):
    rating: int = Field(ge=1, le=5, strict=True)
    comment: str | None = Field(default=None, max_length=1000)


class ReviewMember(CamelModel):
    id: UUID
    display_name: str
    role: Literal["CLIENT", "BUILDER", "ADMIN"]


class ReviewOut(CamelModel):
    id: UUID
    project_id: UUID
    reviewer: ReviewMember
    reviewee: ReviewMember
    rating: int
    comment: str | None
    created_at: datetime
