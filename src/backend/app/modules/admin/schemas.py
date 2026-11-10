"""Pydantic request and response models of `admin` (openapi.yaml, tag `admin`)."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import ConfigDict, Field

from app.modules.accounts.schemas import UserSummaryOut
from app.modules.wallet.service import TransactionType
from app.shared.schemas import CamelModel

ReportReason = Literal["NON_DELIVERY", "POOR_QUALITY", "ABUSE", "OTHER"]
ReportStatus = Literal["OPEN", "RESOLVED"]
Resolution = Literal["RELEASE", "REFUND", "DISMISS"]


class ReportIn(CamelModel):
    model_config = ConfigDict(extra="forbid")

    reason: ReportReason
    description: str = Field(min_length=20, max_length=2000)


class ResolveIn(CamelModel):
    model_config = ConfigDict(extra="forbid")

    resolution: Resolution
    note: str = Field(min_length=1, max_length=2000)


class ViolationReportOut(CamelModel):
    id: UUID
    project_id: UUID
    project_title: str
    reporter: UserSummaryOut
    reason: ReportReason
    description: str
    status: ReportStatus
    resolution: Resolution | None
    resolution_note: str | None
    created_at: datetime
    resolved_at: datetime | None


class AdminTransactionOut(CamelModel):
    id: UUID
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    project_id: UUID | None
    description: str
    # Optional but not nullable in openapi.yaml: left out of the JSON on platform rows.
    user: UserSummaryOut | None = Field(default=None, exclude_if=lambda value: value is None)
    created_at: datetime
