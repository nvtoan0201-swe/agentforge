"""Pydantic request and response models of `agents`, based on `app.shared.schemas.CamelModel`.

Inputs that carry an `AgentConfig` keep it as raw JSON (`dict`), so that the service can validate
it and return `AGENT_CONFIG_INVALID` with field paths instead of the generic `VALIDATION_FAILED`.
"""

from datetime import datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from app.modules.agents.config_schema import AgentConfig, Skill
from app.shared.schemas import CamelModel

VersionStatus = Literal["SUBMITTED", "CHANGES_REQUESTED", "APPROVED"]
DocumentStatus = Literal["PROCESSING", "READY", "FAILED"]

TemplateName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
TemplateDescription = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]


class TemplateInput(CamelModel):
    model_config = ConfigDict(extra="forbid")

    name: TemplateName
    description: TemplateDescription = ""
    config: dict[str, Any]


class TemplateUpdate(CamelModel):
    model_config = ConfigDict(extra="forbid")

    name: TemplateName | None = None
    description: TemplateDescription | None = None
    config: dict[str, Any] | None = None
    is_active: bool | None = None

    @model_validator(mode="after")
    def require_values(self) -> "TemplateUpdate":
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        if any(getattr(self, name) is None for name in self.model_fields_set):
            raise ValueError("provided fields must not be null")
        return self


class DraftInput(CamelModel):
    """`templateId` alone starts the draft from a template; `config` saves the draft."""

    model_config = ConfigDict(extra="forbid")

    template_id: UUID | None = None
    config: dict[str, Any] | None = None

    @model_validator(mode="after")
    def require_one_value(self) -> "DraftInput":
        if (self.template_id is None) == (self.config is None):
            raise ValueError("send either templateId or config")
        return self


class SkillImportInput(CamelModel):
    library_skill_id: UUID


class LibrarySkillCreate(CamelModel):
    model_config = ConfigDict(extra="forbid")

    project_id: UUID
    skill_key: Annotated[str, StringConstraints(min_length=1, max_length=40)]
    name: TemplateName | None = None


class TemplateOut(CamelModel):
    id: UUID
    name: str
    description: str
    config: AgentConfig
    is_active: bool
    updated_at: datetime


class VersionSummaryOut(CamelModel):
    version_no: int
    status: VersionStatus
    submitted_at: datetime


class VersionOut(VersionSummaryOut):
    id: UUID
    project_id: UUID
    config: AgentConfig


class WorkspaceOut(CamelModel):
    project_id: UUID
    template_id: UUID | None
    draft_config: AgentConfig | None
    latest_version_no: int
    versions: list[VersionSummaryOut] = Field(default_factory=list)
    updated_at: datetime


class UserSummaryOut(CamelModel):
    id: UUID
    display_name: str
    role: Literal["CLIENT", "BUILDER", "ADMIN"]


class DocumentOut(CamelModel):
    id: UUID
    file_name: str
    content_type: str
    size_bytes: int
    status: DocumentStatus
    uploaded_by: UserSummaryOut
    created_at: datetime


class LibrarySkillOut(CamelModel):
    id: UUID
    name: str
    when_to_use: str
    skill: Skill
    documents: list[DocumentOut]
    created_at: datetime
