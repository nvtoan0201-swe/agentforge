"""Committed scenarios for API and concurrent transaction tests."""

from uuid import UUID

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.proposals.schemas import ProposalCreate
from app.modules.proposals.service import ProposalService
from app.modules.wallet import repository as wallets
from app.modules.wallet.service import WalletService
from app.shared.db import session_scope
from tests.modules.requests.helpers import create_request

BODY = {
    "coverLetter": "I will build an assistant using your business documents.",
    "priceCents": 10000,
    "estimatedDays": 14,
}


def funded_request(balance: int = 50000) -> UUID:
    request = create_request(status="PUBLISHED")
    with session_scope() as db:
        wallets.ensure_platform_wallet(db)
        WalletService().create_user_wallet(db, STUB_CLIENT_ID)
        WalletService().create_user_wallet(db, STUB_BUILDER_ID)
        if balance:
            WalletService().top_up(db, STUB_CLIENT_ID, balance)
    return request.id


def proposal(request_id: UUID) -> UUID:
    with session_scope() as db:
        return ProposalService().submit(db, request_id, STUB_BUILDER_ID, ProposalCreate(**BODY)).id


def selected_project() -> UUID:
    pid = proposal(funded_request())
    with session_scope() as db:
        return ProposalService().select(db, pid, STUB_CLIENT_ID).id
