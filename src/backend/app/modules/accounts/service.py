"""Public interface of `accounts` (modules.md, Section 5.1).

STUB - replaced by feature 002. Returns fixed users so that other modules and `shared/auth.py`
can be built and tested before the real tables exist.
"""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.errors import BUILDER_NOT_APPROVED
from app.shared.errors import AppError
from app.shared.pagination import Page, PageParams

Role = Literal["CLIENT", "BUILDER", "ADMIN"]
UserStatus = Literal["ACTIVE", "BLOCKED"]
ApprovalStatus = Literal["PENDING", "APPROVED", "REJECTED"]


@dataclass(frozen=True)
class UserSummary:
    id: UUID
    display_name: str
    role: Role
    status: UserStatus


@dataclass(frozen=True)
class UserAccount:
    """Fields of the `Me` schema in openapi.yaml."""

    id: UUID
    email: str
    display_name: str
    role: Role
    status: UserStatus
    builder_approval_status: ApprovalStatus | None
    created_at: datetime


@dataclass(frozen=True)
class BuilderCard:
    user: UserSummary
    headline: str
    skills: list[str]
    rating_avg: float
    rating_count: int


# Fixed stub users. The IDs are stable so that tests and other stubs can refer to them.
STUB_ADMIN_ID = UUID("00000000-0000-4000-8000-000000000001")
STUB_CLIENT_ID = UUID("00000000-0000-4000-8000-000000000002")
STUB_BUILDER_ID = UUID("00000000-0000-4000-8000-000000000003")
STUB_PENDING_BUILDER_ID = UUID("00000000-0000-4000-8000-000000000004")
STUB_BLOCKED_CLIENT_ID = UUID("00000000-0000-4000-8000-000000000005")
# Second client of the shared seed (data-model.md, Section 6); feature 003 owns their published
# request.
STUB_CLIENT_OTHER_ID = UUID("00000000-0000-4000-8000-000000000006")

_CREATED_AT = datetime(2026, 10, 23, tzinfo=UTC)
_STUB_ACCOUNTS: dict[UUID, UserAccount] = {
    account.id: account
    for account in (
        UserAccount(
            STUB_ADMIN_ID, "admin@agentforge.test", "Admin", "ADMIN", "ACTIVE", None, _CREATED_AT
        ),
        UserAccount(
            STUB_CLIENT_ID,
            "client1@agentforge.test",
            "Client One",
            "CLIENT",
            "ACTIVE",
            None,
            _CREATED_AT,
        ),
        UserAccount(
            STUB_BUILDER_ID,
            "builder1@agentforge.test",
            "Builder One",
            "BUILDER",
            "ACTIVE",
            "APPROVED",
            _CREATED_AT,
        ),
        UserAccount(
            STUB_PENDING_BUILDER_ID,
            "builder3@agentforge.test",
            "Builder Three",
            "BUILDER",
            "ACTIVE",
            "PENDING",
            _CREATED_AT,
        ),
        UserAccount(
            STUB_BLOCKED_CLIENT_ID,
            "blocked@agentforge.test",
            "Blocked Client",
            "CLIENT",
            "BLOCKED",
            None,
            _CREATED_AT,
        ),
        UserAccount(
            STUB_CLIENT_OTHER_ID,
            "client2@agentforge.test",
            "Client Two",
            "CLIENT",
            "ACTIVE",
            None,
            _CREATED_AT,
        ),
    )
}


def _summary(account: UserAccount) -> UserSummary:
    return UserSummary(account.id, account.display_name, account.role, account.status)


def _account(user_id: UUID) -> UserAccount:
    account = _STUB_ACCOUNTS.get(user_id)
    if account is None:
        raise AppError("NOT_FOUND")
    return account


class UserService:
    def get_user(self, db: Session, user_id: UUID) -> UserSummary:
        return _summary(_account(user_id))

    def get_users(self, db: Session, user_ids: list[UUID]) -> dict[UUID, UserSummary]:
        return {uid: _summary(_STUB_ACCOUNTS[uid]) for uid in user_ids if uid in _STUB_ACCOUNTS}

    def list_users(
        self,
        db: Session,
        role: str | None,
        status: str | None,
        q: str | None,
        page: int,
        page_size: int,
    ) -> Page[UserAccount]:
        accounts = list(_STUB_ACCOUNTS.values())
        params = PageParams(page=page, page_size=page_size)
        items = accounts[params.offset : params.offset + page_size]
        return Page[UserAccount].build(items, len(accounts), params)

    def block_user(self, db: Session, user_id: UUID) -> None:
        _account(user_id)

    def unblock_user(self, db: Session, user_id: UUID) -> None:
        _account(user_id)


class BuilderService:
    def require_approved_builder(self, db: Session, user_id: UUID) -> None:
        if _account(user_id).builder_approval_status != "APPROVED":
            raise AppError(
                BUILDER_NOT_APPROVED,
                status=403,
                message="Your builder profile is not approved yet.",
            )

    def get_builder_card(self, db: Session, user_id: UUID) -> BuilderCard:
        account = _account(user_id)
        if account.role != "BUILDER":
            raise AppError("NOT_FOUND")
        return BuilderCard(_summary(account), "No-code agent builder", ["FAQ", "Support"], 4.5, 2)

    def get_builder_cards(self, db: Session, user_ids: list[UUID]) -> dict[UUID, BuilderCard]:
        cards: dict[UUID, BuilderCard] = {}
        for user_id in dict.fromkeys(user_ids):
            if user_id in _STUB_ACCOUNTS:
                cards[user_id] = self.get_builder_card(db, user_id)
        return cards

    def list_builders(
        self, db: Session, approval_status: str, page: int, page_size: int
    ) -> Page[BuilderCard]:
        cards = [
            self.get_builder_card(db, account.id)
            for account in _STUB_ACCOUNTS.values()
            if account.builder_approval_status == approval_status
        ]
        params = PageParams(page=page, page_size=page_size)
        return Page[BuilderCard].build(
            cards[params.offset : params.offset + page_size], len(cards), params
        )

    def set_approval(self, db: Session, user_id: UUID, approved: bool) -> None:
        _account(user_id)

    def record_rating(self, db: Session, builder_id: UUID, rating: int) -> None:
        _account(builder_id)
