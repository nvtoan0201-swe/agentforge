"""Wallet endpoints: TC-004-003 to TC-004-007 (openapi.yaml, tag `wallet`)."""

from collections.abc import Callable
from typing import Any
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.wallet.service import EscrowService
from tests.modules.wallet.helpers import (
    balance_of,
    committed,
    count_transactions,
    new_user_wallet,
)

AuthHeaders = Callable[..., dict[str, str]]

WALLET_URL = "/api/v1/wallet"
TOP_UP_URL = "/api/v1/wallet/top-up"
TRANSACTIONS_URL = "/api/v1/wallet/transactions"


@pytest.fixture
def client_wallet(client: TestClient) -> None:
    """A wallet of 1,000 cents for the stub client. `client` empties the tables afterwards."""
    committed(lambda session: new_user_wallet(session, 1_000, user_id=STUB_CLIENT_ID))


def _balance(user_id: UUID) -> int:
    return committed(lambda session: balance_of(session, user_id))


def _transaction_count(transaction_type: str | None = None) -> int:
    return committed(lambda session: count_transactions(session, transaction_type))


def _top_up(client: TestClient, headers: dict[str, str], amount: Any) -> Any:
    return client.post(TOP_UP_URL, json={"amountCents": amount}, headers=headers)


@pytest.mark.usefixtures("client_wallet")
def test_top_up_boundary_amounts(client: TestClient, auth_headers: AuthHeaders) -> None:
    """TC-004-003"""
    headers = auth_headers("CLIENT")

    first = _top_up(client, headers, 1)
    second = _top_up(client, headers, 1_000_000)

    assert first.status_code == 200
    assert first.json()["data"] == {"balanceCents": 1_001, "heldCents": 0, "currency": "USD"}
    assert second.json()["data"]["balanceCents"] == 1_001_001
    assert _balance(STUB_CLIENT_ID) == 1_001_001
    assert _transaction_count("TOPUP") == 3


@pytest.mark.usefixtures("client_wallet")
@pytest.mark.parametrize("amount", [0, -5, 1_000_001, 10.5, "100"])
def test_top_up_rejects_invalid_amounts(
    client: TestClient, auth_headers: AuthHeaders, amount: Any
) -> None:
    """TC-004-004 (amount)"""
    response = _top_up(client, auth_headers("CLIENT"), amount)

    assert response.status_code == 400
    assert response.json()["error"]["code"] == "VALIDATION_FAILED"
    assert _balance(STUB_CLIENT_ID) == 1_000
    assert _transaction_count() == 1


def test_builder_cannot_top_up(client: TestClient, auth_headers: AuthHeaders) -> None:
    """TC-004-004 (role)"""
    committed(lambda session: new_user_wallet(session, user_id=STUB_BUILDER_ID))

    response = _top_up(client, auth_headers("BUILDER"), 100)

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"
    assert _balance(STUB_BUILDER_ID) == 0
    assert _transaction_count() == 0


def test_wallet_requires_sign_in(client: TestClient) -> None:
    assert client.get(WALLET_URL).status_code == 401
    assert client.get(TRANSACTIONS_URL).status_code == 401


@pytest.mark.usefixtures("client_wallet")
def test_wallet_shows_balance_and_held_total(client: TestClient, auth_headers: AuthHeaders) -> None:
    """TC-004-005"""

    def hold_two_escrows(session: Session) -> None:
        builder_id = new_user_wallet(session)
        EscrowService().hold(session, uuid4(), STUB_CLIENT_ID, builder_id, 300)
        EscrowService().hold(session, uuid4(), STUB_CLIENT_ID, builder_id, 200)
        refunded = uuid4()
        EscrowService().hold(session, refunded, STUB_CLIENT_ID, builder_id, 100)
        EscrowService().refund(session, refunded)

    committed(hold_two_escrows)

    response = client.get(WALLET_URL, headers=auth_headers("CLIENT"))

    assert response.status_code == 200
    assert response.json()["data"] == {"balanceCents": 500, "heldCents": 500, "currency": "USD"}


@pytest.mark.usefixtures("client_wallet")
def test_users_see_only_their_own_wallet_and_transactions(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    """TC-004-006"""
    committed(lambda session: new_user_wallet(session, 777_777))

    wallet = client.get(WALLET_URL, headers=auth_headers("CLIENT")).json()["data"]
    history = client.get(TRANSACTIONS_URL, headers=auth_headers("CLIENT")).json()

    assert wallet["balanceCents"] == 1_000
    assert [item["amountCents"] for item in history["data"]] == [1_000]
    assert history["meta"]["totalItems"] == 1


@pytest.mark.usefixtures("client_wallet")
def test_history_is_newest_first_and_paginated(
    client: TestClient, auth_headers: AuthHeaders
) -> None:
    """TC-004-007"""
    headers = auth_headers("CLIENT")
    for amount in (2, 3):
        _top_up(client, headers, amount)

    first_page = client.get(TRANSACTIONS_URL, params={"pageSize": 2}, headers=headers).json()
    second_page = client.get(
        TRANSACTIONS_URL, params={"page": 2, "pageSize": 2}, headers=headers
    ).json()

    assert [item["amountCents"] for item in first_page["data"]] == [3, 2]
    assert [item["balanceAfterCents"] for item in first_page["data"]] == [1_005, 1_002]
    assert [item["amountCents"] for item in second_page["data"]] == [1_000]
    assert first_page["meta"] == {"page": 1, "pageSize": 2, "totalItems": 3, "totalPages": 2}
    item = first_page["data"][0]
    assert set(item) == {
        "id",
        "type",
        "amountCents",
        "balanceAfterCents",
        "projectId",
        "description",
        "createdAt",
    }
    assert (item["type"], item["projectId"], item["description"]) == ("TOPUP", None, "Demo top-up")


@pytest.mark.usefixtures("client_wallet")
def test_history_can_be_filtered_by_type(client: TestClient, auth_headers: AuthHeaders) -> None:
    committed(
        lambda session: EscrowService().hold(
            session, uuid4(), STUB_CLIENT_ID, new_user_wallet(session), 400
        )
    )

    response = client.get(
        TRANSACTIONS_URL, params={"type": "ESCROW_HOLD"}, headers=auth_headers("CLIENT")
    )

    assert [item["amountCents"] for item in response.json()["data"]] == [-400]


def test_builder_reads_own_wallet(client: TestClient, auth_headers: AuthHeaders) -> None:
    committed(lambda session: new_user_wallet(session, user_id=STUB_BUILDER_ID))

    response = client.get(WALLET_URL, headers=auth_headers("BUILDER"))

    assert response.json()["data"] == {"balanceCents": 0, "heldCents": 0, "currency": "USD"}
