"""Pydantic request and response models of `wallet` (openapi.yaml, tag `wallet`)."""

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field

from app.modules.wallet.service import (
    MAX_TOP_UP_CENTS,
    MIN_TOP_UP_CENTS,
    TransactionType,
)
from app.shared.schemas import CamelModel


class WalletOut(CamelModel):
    balance_cents: int
    held_cents: int
    currency: Literal["USD"] = "USD"


class TopUpIn(CamelModel):
    amount_cents: int = Field(ge=MIN_TOP_UP_CENTS, le=MAX_TOP_UP_CENTS, strict=True)


class TransactionOut(CamelModel):
    id: UUID
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    project_id: UUID | None
    description: str
    created_at: datetime
