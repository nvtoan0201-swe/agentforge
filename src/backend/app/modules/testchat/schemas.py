"""Pydantic request and response models of `testchat`, based on `app.shared.schemas.CamelModel`.

Field names follow the schemas of `openapi.yaml` (tag `testchat`).
"""

from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import Field

from app.modules.proposals.schemas import UserOut
from app.shared.schemas import CamelModel

MESSAGE_LIMIT = 50

ChatSessionStatus = Literal["OPEN", "CLOSED"]


class ChatSessionOut(CamelModel):
    """`ChatSession`."""

    id: UUID
    project_id: UUID
    version_no: int
    status: ChatSessionStatus
    message_count: int
    message_limit: int = MESSAGE_LIMIT
    created_at: datetime


class CitationOut(CamelModel):
    """`Citation`."""

    document_id: UUID
    file_name: str
    chunk_index: int
    excerpt: str = Field(max_length=300)


class ActionUseOut(CamelModel):
    """`ActionUse`."""

    action_key: str
    mock_response: Any


class ChatMessageOut(CamelModel):
    """`ChatMessage`."""

    id: UUID
    role: Literal["USER", "AGENT"]
    content: str
    skill_key: str | None
    citations: list[CitationOut]
    actions: list[ActionUseOut]
    handoff: bool
    created_at: datetime


class ChatMessageInput(CamelModel):
    content: str = Field(min_length=1, max_length=2000)


class ChangeRequestInput(CamelModel):
    feedback: str = Field(min_length=1, max_length=2000)


class ProjectNoteInput(CamelModel):
    content: str = Field(min_length=1, max_length=2000)


class ProjectNoteOut(CamelModel):
    """`ProjectNote`: `author` is a `UserSummary`."""

    id: UUID
    author: UserOut
    content: str
    created_at: datetime
