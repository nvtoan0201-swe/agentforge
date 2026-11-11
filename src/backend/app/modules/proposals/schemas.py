"""Request and response models matching the proposals OpenAPI contract."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import ConfigDict, Field, StringConstraints

from app.shared.schemas import CamelModel

ProposalStatus = Literal["SUBMITTED", "ACCEPTED", "REJECTED", "WITHDRAWN"]
ProjectStatus = Literal[
    "IN_PROGRESS", "SUBMITTED", "REVISION_REQUESTED", "APPROVED", "CANCELLED", "DISPUTED"
]
ProposalSort = Literal[
    "priceCents", "-priceCents", "createdAt", "-createdAt", "builderRating", "-builderRating"
]


class ProposalCreate(CamelModel):
    model_config = ConfigDict(extra="forbid")
    cover_letter: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=20, max_length=3000)
    ]
    price_cents: Annotated[int, Field(strict=True, ge=1, le=9223372036854775807)]
    estimated_days: Annotated[int, Field(strict=True, ge=1, le=365)]


class UserOut(CamelModel):
    id: UUID
    display_name: str
    role: Literal["CLIENT", "BUILDER", "ADMIN"]


class BuilderCardOut(CamelModel):
    user: UserOut
    headline: str
    skills: list[str]
    rating_avg: float
    rating_count: int


class ProposalOut(CamelModel):
    id: UUID
    request_id: UUID
    request_title: str
    builder: BuilderCardOut
    cover_letter: str
    price_cents: int
    estimated_days: int
    status: ProposalStatus
    created_at: datetime


class ProjectOut(CamelModel):
    id: UUID
    request_id: UUID
    title: str
    client: UserOut
    builder: UserOut
    price_cents: int
    status: ProjectStatus
    revision_count: int
    revisions_left: int
    latest_version_no: int
    has_open_report: bool
    created_at: datetime
    approved_at: datetime | None
    cancelled_at: datetime | None
