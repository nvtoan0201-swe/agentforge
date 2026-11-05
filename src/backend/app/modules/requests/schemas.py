"""Pydantic request and response models of `requests`, based on `app.shared.schemas.CamelModel`.

Field names stay snake_case in Python and are exposed as camelCase JSON. The same `BriefSchema`
validates AI output, client edits and data read back from `jsonb`.
"""

from datetime import date, datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints, model_validator

from app.shared.schemas import CamelModel

RequestStatus = Literal["DRAFT", "PUBLISHED", "ASSIGNED", "CANCELLED"]

RequestSort = Literal[
    "createdAt",
    "-createdAt",
    "publishedAt",
    "-publishedAt",
    "budgetCents",
    "-budgetCents",
    "deadline",
    "-deadline",
]

ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=300)]
LongText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=3000)]


class FollowUpItem(CamelModel):
    question: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
    answer: Annotated[
        str | None, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
    ] = None


class BriefSchema(CamelModel):
    goal: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)]
    required_documents: list[ShortText] = Field(default_factory=list, max_length=20)
    sample_questions: list[ShortText] = Field(min_length=1, max_length=20)
    scope: LongText
    out_of_scope: list[ShortText] = Field(default_factory=list, max_length=20)


class RequestCreate(CamelModel):
    description: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=20, max_length=5000)
    ]


class AnswersInput(CamelModel):
    """One answer per follow-up question, in the same order.

    `None` and blank answers are accepted by the schema so that the service can return the
    documented business error `REQUEST_QUESTIONS_UNANSWERED` instead of a generic validation error.
    """

    answers: list[Annotated[str | None, StringConstraints(max_length=1000)]] = Field(
        min_length=2, max_length=3
    )


class RequestUpdate(CamelModel):
    """A partial update of a draft. `null` clears `title`, `budgetCents` or `deadline`; publishing
    still requires them. `brief` cannot be cleared."""

    model_config = ConfigDict(extra="forbid")

    title: Annotated[
        str | None, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
    ] = None
    brief: BriefSchema | None = None
    budget_cents: Annotated[int | None, Field(gt=0)] = None
    deadline: date | None = None

    @model_validator(mode="after")
    def require_at_least_one_value(self) -> "RequestUpdate":
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        if "brief" in self.model_fields_set and self.brief is None:
            raise ValueError("brief must not be null")
        return self


class UserSummaryOut(CamelModel):
    id: UUID
    display_name: str
    role: Literal["CLIENT", "BUILDER", "ADMIN"]


class RequestOut(CamelModel):
    id: UUID
    client: UserSummaryOut
    title: str | None
    description: str
    follow_up: list[FollowUpItem]
    brief: BriefSchema | None
    budget_cents: int | None
    deadline: date | None
    status: RequestStatus
    proposal_count: int
    published_at: datetime | None
    created_at: datetime
    updated_at: datetime
