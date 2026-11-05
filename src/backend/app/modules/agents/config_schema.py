"""`AgentConfig`, the declarative agent configuration (data-model.md, Section 5).

The same model validates templates, drafts and versions. A draft may be incomplete (empty
`instructions`); `require_complete` adds the rules a submitted version must meet. Document IDs are
checked against the database by the service, not here.
"""

import json
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints, field_validator

from app.shared.schemas import CamelModel

MAX_SAMPLE_ANSWERS = 20
MAX_HANDOFF_RULES = 10
MAX_API_ACTIONS = 10
MAX_SKILLS = 10
MAX_PARAMETERS = 10
MAX_MOCK_RESPONSE_BYTES = 20 * 1024
MAX_INSTRUCTIONS = 8000

Key = Annotated[str, StringConstraints(pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$", max_length=40)]
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
Text300 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=300)]
Text500 = Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
RequiredText500 = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=500)
]
RequiredText1000 = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]
Instructions = Annotated[str, StringConstraints(strip_whitespace=True, max_length=MAX_INSTRUCTIONS)]


class ConfigModel(CamelModel):
    model_config = ConfigDict(extra="forbid")


class SampleAnswer(ConfigModel):
    question: RequiredText1000
    answer: RequiredText1000


class HandoffRule(ConfigModel):
    key: Key
    condition: RequiredText500
    message: RequiredText500


class ActionParameter(ConfigModel):
    name: Annotated[str, StringConstraints(pattern=r"^[a-zA-Z_][a-zA-Z0-9_]*$", max_length=40)]
    type: Literal["string", "number", "boolean"]
    description: Text300 = ""
    required: bool


class ApiAction(ConfigModel):
    key: Key
    name: Name
    description: RequiredText500
    method: Literal["GET", "POST"]
    url: Annotated[str, StringConstraints(strip_whitespace=True, max_length=500)]
    parameters: list[ActionParameter] = Field(default_factory=list, max_length=MAX_PARAMETERS)
    mock_response: Any = None

    @field_validator("url")
    @classmethod
    def require_https(cls, url: str) -> str:
        parts = urlsplit(url)
        if parts.scheme != "https" or not parts.hostname:
            raise ValueError("must be an absolute URL starting with https://")
        return url

    @field_validator("mock_response")
    @classmethod
    def limit_mock_size(cls, value: Any) -> Any:
        if len(json.dumps(value, ensure_ascii=False).encode()) > MAX_MOCK_RESPONSE_BYTES:
            raise ValueError("must be at most 20 KB of JSON")
        return value

    @field_validator("parameters")
    @classmethod
    def require_unique_parameter_names(cls, parameters: list[ActionParameter]) -> Any:
        _require_unique([p.name for p in parameters], "parameter name")
        return parameters


class Skill(ConfigModel):
    key: Key
    name: Name
    when_to_use: RequiredText500
    instructions: Instructions = ""
    document_ids: list[UUID] = Field(default_factory=list)
    api_actions: list[ApiAction] = Field(default_factory=list, max_length=MAX_API_ACTIONS)

    @field_validator("api_actions")
    @classmethod
    def require_unique_action_keys(cls, actions: list[ApiAction]) -> Any:
        _require_unique([a.key for a in actions], "action key")
        return actions

    @field_validator("document_ids")
    @classmethod
    def require_unique_documents(cls, document_ids: list[UUID]) -> Any:
        _require_unique([str(d) for d in document_ids], "document")
        return document_ids


class AgentConfig(ConfigModel):
    schema_version: Literal[1] = 1
    name: Name
    description: Text500 = ""
    instructions: Instructions = ""
    sample_answers: list[SampleAnswer] = Field(default_factory=list, max_length=MAX_SAMPLE_ANSWERS)
    document_ids: list[UUID] = Field(default_factory=list)
    handoff_rules: list[HandoffRule] = Field(default_factory=list, max_length=MAX_HANDOFF_RULES)
    api_actions: list[ApiAction] = Field(default_factory=list, max_length=MAX_API_ACTIONS)
    skills: list[Skill] = Field(default_factory=list, max_length=MAX_SKILLS)

    @field_validator("handoff_rules")
    @classmethod
    def require_unique_handoff_keys(cls, rules: list[HandoffRule]) -> Any:
        _require_unique([r.key for r in rules], "handoff key")
        return rules

    @field_validator("api_actions")
    @classmethod
    def require_unique_action_keys(cls, actions: list[ApiAction]) -> Any:
        _require_unique([a.key for a in actions], "action key")
        return actions

    @field_validator("skills")
    @classmethod
    def require_unique_skill_keys(cls, skills: list[Skill]) -> Any:
        _require_unique([s.key for s in skills], "skill key")
        return skills

    @field_validator("document_ids")
    @classmethod
    def require_unique_documents(cls, document_ids: list[UUID]) -> Any:
        _require_unique([str(d) for d in document_ids], "document")
        return document_ids

    def all_document_ids(self) -> list[UUID]:
        """Agent-level documents, then each skill's, without duplicates."""
        ids = [*self.document_ids, *(d for skill in self.skills for d in skill.document_ids)]
        return list(dict.fromkeys(ids))

    def to_json(self) -> dict[str, Any]:
        """The camelCase JSON stored in `jsonb` and returned by the API."""
        return self.model_dump(mode="json", by_alias=True)


def empty_config(name: str = "Untitled agent") -> AgentConfig:
    """The draft of an agent that has not been configured yet."""
    return AgentConfig(name=name)


def _require_unique(values: list[str], label: str) -> None:
    duplicates = sorted({value for value in values if values.count(value) > 1})
    if duplicates:
        raise ValueError(f"duplicate {label}: {', '.join(duplicates)}")
