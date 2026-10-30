"""Public interface of `wallet` (modules.md, Section 5.6).

STUB - replaced by feature 004. Money operations succeed without changing anything; every client
can pay.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.shared.pagination import Page, PageParams

TransactionType = Literal[
    "TOPUP",
    "ESCROW_HOLD",
    "ESCROW_RELEASE",
    "PLATFORM_FEE",
    "ESCROW_REFUND",
    "USAGE_CHARGE",
    "USAGE_REVENUE",
]


@dataclass(frozen=True)
class TransactionFilter:
    user_id: UUID | None = None
    project_id: UUID | None = None
    type: TransactionType | None = None


@dataclass(frozen=True)
class Transaction:
    id: UUID
    user_id: UUID | None
    type: TransactionType
    amount_cents: int
    balance_after_cents: int
    project_id: UUID | None
    description: str
    created_at: datetime


class EscrowService:
    def hold(
        self, db: Session, project_id: UUID, client_id: UUID, builder_id: UUID, amount_cents: int
    ) -> UUID:
        return uuid.uuid5(uuid.NAMESPACE_URL, f"escrow/{project_id}")

    def release(self, db: Session, project_id: UUID) -> None:
        return None

    def refund(self, db: Session, project_id: UUID) -> None:
        return None


class WalletService:
    def list_all_transactions(
        self, db: Session, filters: TransactionFilter, page: int, page_size: int
    ) -> Page[Transaction]:
        topup = Transaction(
            id=UUID("00000000-0000-4000-8000-000000000601"),
            user_id=filters.user_id,
            type="TOPUP",
            amount_cents=500_000,
            balance_after_cents=500_000,
            project_id=None,
            description="Demo top-up",
            created_at=datetime(2026, 10, 23, tzinfo=UTC),
        )
        return Page[Transaction].build([topup], 1, PageParams(page=page, page_size=page_size))


class UsageService:
    def can_pay(self, db: Session, client_id: UUID, amount_cents: int) -> bool:
        return True

    def charge_answer(
        self, db: Session, client_id: UUID, project_id: UUID, amount_cents: int
    ) -> None:
        return None
