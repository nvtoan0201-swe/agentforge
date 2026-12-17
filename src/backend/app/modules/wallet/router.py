"""Endpoints of `wallet` (openapi.yaml, tag `wallet`; auth-and-permissions.md, Section 3.5)."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.wallet.schemas import TopUpIn, TransactionOut, WalletOut
from app.modules.wallet.service import TransactionType, WalletService
from app.shared.auth import CurrentUser, CurrentUserDep, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.schemas import DataResponse

router = APIRouter(tags=["wallet"])

DbDep = Annotated[Session, Depends(get_db, scope="function")]
ClientDep = Annotated[CurrentUser, Depends(require_roles("CLIENT"))]


@router.get("/wallet", response_model=DataResponse[WalletOut], operation_id="getMyWallet")
def get_my_wallet(user: CurrentUserDep, db: DbDep) -> DataResponse[WalletOut]:
    summary = WalletService().get_wallet(db, user.id)
    return DataResponse(data=WalletOut.model_validate(summary))


@router.post("/wallet/top-up", response_model=DataResponse[WalletOut], operation_id="topUpWallet")
def top_up_wallet(body: TopUpIn, user: ClientDep, db: DbDep) -> DataResponse[WalletOut]:
    summary = WalletService().top_up(db, user.id, body.amount_cents)
    return DataResponse(data=WalletOut.model_validate(summary))


@router.get(
    "/wallet/transactions",
    response_model=Page[TransactionOut],
    operation_id="listMyTransactions",
)
def list_my_transactions(
    user: CurrentUserDep,
    db: DbDep,
    params: Annotated[PageParams, Depends(page_params)],
    transaction_type: Annotated[TransactionType | None, Query(alias="type")] = None,
) -> Page[TransactionOut]:
    page = WalletService().list_my_transactions(
        db, user.id, transaction_type, params.page, params.page_size
    )
    items = [TransactionOut.model_validate(item) for item in page.data]
    return Page[TransactionOut](data=items, meta=page.meta)
