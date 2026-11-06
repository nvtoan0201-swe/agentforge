"""API permissions, validation, pagination and atomic money operations for feature 005."""

from collections.abc import Callable
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.service import (
    STUB_CLIENT_ID,
    STUB_CLIENT_OTHER_ID,
    STUB_PENDING_BUILDER_ID,
)
from app.modules.proposals.models import Project, Proposal
from app.modules.requests.models import Request
from app.shared.auth import create_access_token
from app.shared.db import session_scope
from tests.modules.proposals.helpers import BODY, funded_request, proposal
from tests.modules.wallet.helpers import balance_of, count_transactions, escrow_status


def headers(uid: UUID, role: str = "CLIENT") -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(uid, role).token}"}


def test_submit_compare_mine_withdraw(
    client: TestClient, auth_headers: Callable, db: Session
) -> None:
    rid = funded_request()
    response = client.post(
        f"/api/v1/requests/{rid}/proposals", headers=auth_headers("BUILDER"), json=BODY
    )
    assert response.status_code == 201, response.text
    item = response.json()["data"]
    assert item["status"] == "SUBMITTED"
    assert set(item["builder"]["user"]) == {"id", "displayName", "role"}
    pid = item["id"]
    duplicate = client.post(
        f"/api/v1/requests/{rid}/proposals", headers=auth_headers("BUILDER"), json=BODY
    )
    assert duplicate.json()["error"]["code"] == "PROPOSAL_ALREADY_SUBMITTED"
    comparison = client.get(
        f"/api/v1/requests/{rid}/proposals?pageSize=1&sort=-builderRating", headers=auth_headers()
    )
    assert comparison.status_code == 200
    assert comparison.json()["meta"]["totalItems"] == 1
    mine = client.get("/api/v1/proposals/mine?status=SUBMITTED", headers=auth_headers("BUILDER"))
    assert mine.json()["data"][0]["id"] == pid
    withdrawn = client.post(f"/api/v1/proposals/{pid}/withdraw", headers=auth_headers("BUILDER"))
    assert withdrawn.json()["data"]["status"] == "WITHDRAWN"
    assert (
        client.post(f"/api/v1/proposals/{pid}/withdraw", headers=auth_headers("BUILDER")).json()[
            "error"
        ]["code"]
        == "PROPOSAL_NOT_ACTIVE"
    )
    assert (
        client.post(
            f"/api/v1/requests/{rid}/proposals", headers=auth_headers("BUILDER"), json=BODY
        ).status_code
        == 409
    )


@pytest.mark.parametrize(
    "field,value",
    [
        ("priceCents", 0),
        ("priceCents", 1.5),
        ("priceCents", True),
        ("priceCents", 2**63),
        ("coverLetter", "short"),
        ("coverLetter", " " * 20),
        ("coverLetter", "x" * 3001),
        ("estimatedDays", 0),
        ("estimatedDays", 366),
        ("estimatedDays", 1.5),
    ],
)
def test_invalid_input(
    client: TestClient, auth_headers: Callable, field: str, value: object
) -> None:
    rid = funded_request()
    response = client.post(
        f"/api/v1/requests/{rid}/proposals",
        headers=auth_headers("BUILDER"),
        json={**BODY, field: value},
    )
    assert response.status_code == 400
    with session_scope() as db:
        assert db.scalar(select(func.count()).select_from(Proposal)) == 0


def test_roles_ownership_and_pending_builder(client: TestClient, auth_headers: Callable) -> None:
    rid = funded_request()
    path = f"/api/v1/requests/{rid}/proposals"
    assert client.post(path, json=BODY).status_code == 401
    assert client.post(path, headers=auth_headers(), json=BODY).status_code == 403
    pending = client.post(path, headers=headers(STUB_PENDING_BUILDER_ID, "BUILDER"), json=BODY)
    assert pending.json()["error"]["code"] == "BUILDER_NOT_APPROVED"
    assert client.get(path, headers=headers(STUB_CLIENT_OTHER_ID)).status_code == 404
    assert client.get(path, headers=auth_headers("BUILDER")).status_code == 404
    assert client.get(path, headers=auth_headers("ADMIN")).status_code == 200


def test_select_cancel_atomic(client: TestClient, auth_headers: Callable, db: Session) -> None:
    rid = funded_request()
    pid = proposal(rid)
    assert (
        client.post(
            f"/api/v1/proposals/{pid}/select", headers=headers(STUB_CLIENT_OTHER_ID)
        ).status_code
        == 404
    )
    result = client.post(f"/api/v1/proposals/{pid}/select", headers=auth_headers())
    assert result.status_code == 200, result.text
    project = result.json()["data"]
    project_id = UUID(project["id"])
    assert project["latestVersionNo"] == 0 and project["revisionsLeft"] == 2
    assert escrow_status(db, project_id) == "HELD"
    assert balance_of(db, STUB_CLIENT_ID) == 40000
    assert db.get(Request, rid).status == "ASSIGNED"
    assert db.get(Proposal, pid).status == "ACCEPTED"
    assert (
        client.get(
            f"/api/v1/projects/{project_id}", headers=headers(STUB_CLIENT_OTHER_ID)
        ).status_code
        == 404
    )
    assert (
        client.get(f"/api/v1/projects/{project_id}", headers=auth_headers("ADMIN")).status_code
        == 200
    )
    assert (
        client.get("/api/v1/projects", headers=headers(STUB_CLIENT_OTHER_ID)).json()["data"] == []
    )
    assert (
        len(
            client.get(
                "/api/v1/projects?status=IN_PROGRESS", headers=auth_headers("BUILDER")
            ).json()["data"]
        )
        == 1
    )
    assert (
        client.post(
            f"/api/v1/projects/{project_id}/cancel", headers=auth_headers("BUILDER")
        ).status_code
        == 403
    )
    cancelled = client.post(f"/api/v1/projects/{project_id}/cancel", headers=auth_headers())
    assert cancelled.json()["data"]["status"] == "CANCELLED"
    db.expire_all()
    assert escrow_status(db, project_id) == "REFUNDED"
    assert balance_of(db, STUB_CLIENT_ID) == 50000
    assert count_transactions(db, "ESCROW_REFUND") == 1
    assert (
        client.post(f"/api/v1/projects/{project_id}/cancel", headers=auth_headers()).status_code
        == 409
    )


def test_insufficient_balance_rolls_everything_back(
    client: TestClient, auth_headers: Callable, db: Session
) -> None:
    rid = funded_request(balance=1)
    pid = proposal(rid)
    result = client.post(f"/api/v1/proposals/{pid}/select", headers=auth_headers())
    assert result.json()["error"]["code"] == "WALLET_INSUFFICIENT_BALANCE"
    assert db.scalar(select(func.count()).select_from(Project)) == 0
    assert db.get(Request, rid).status == "PUBLISHED"
    assert db.get(Proposal, pid).status == "SUBMITTED"
    assert balance_of(db, STUB_CLIENT_ID) == 1
    assert count_transactions(db, "ESCROW_HOLD") == 0


def test_request_cancellation_rejects_proposals(
    client: TestClient, auth_headers: Callable, db: Session
) -> None:
    rid = funded_request()
    pid = proposal(rid)
    result = client.post(f"/api/v1/requests/{rid}/cancel", headers=auth_headers())
    assert result.status_code == 200
    assert db.get(Proposal, pid).status == "REJECTED"
    assert (
        client.post(
            f"/api/v1/requests/{rid}/proposals", headers=auth_headers("BUILDER"), json=BODY
        ).json()["error"]["code"]
        == "REQUEST_NOT_PUBLISHED"
    )


def test_unknown_project(client: TestClient, auth_headers: Callable) -> None:
    assert client.get(f"/api/v1/projects/{uuid4()}", headers=auth_headers()).status_code == 404


@pytest.mark.parametrize("status", ["DRAFT", "ASSIGNED", "CANCELLED"])
def test_nonpublished_request_cannot_receive_proposals(
    client: TestClient, auth_headers: Callable, status: str
) -> None:
    from tests.modules.requests.helpers import create_request

    request = create_request(status=status)
    result = client.post(
        f"/api/v1/requests/{request.id}/proposals", headers=auth_headers("BUILDER"), json=BODY
    )
    assert result.json()["error"]["code"] == "REQUEST_NOT_PUBLISHED"


@pytest.mark.parametrize("status", ["ACCEPTED", "REJECTED"])
def test_closed_proposal_cannot_be_withdrawn(
    client: TestClient, auth_headers: Callable, status: str
) -> None:
    pid = proposal(funded_request())
    with session_scope() as session:
        session.get(Proposal, pid).status = status
    result = client.post(f"/api/v1/proposals/{pid}/withdraw", headers=auth_headers("BUILDER"))
    assert result.json()["error"]["code"] == "PROPOSAL_NOT_ACTIVE"


def test_failure_after_hold_rolls_back_wallet_and_all_rows(
    client: TestClient, auth_headers: Callable, db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.modules.wallet.service import EscrowService
    from app.shared.errors import AppError

    rid = funded_request()
    pid = proposal(rid)
    original = EscrowService.hold

    def fail_after_hold(
        self: EscrowService,
        session: Session,
        project_id: UUID,
        client_id: UUID,
        builder_id: UUID,
        amount: int,
    ) -> UUID:
        assert session.get(Project, project_id) is not None
        original(self, session, project_id, client_id, builder_id, amount)
        raise AppError("CONFLICT")

    monkeypatch.setattr(EscrowService, "hold", fail_after_hold)
    result = client.post(f"/api/v1/proposals/{pid}/select", headers=auth_headers())
    assert result.status_code == 409
    assert db.scalar(select(func.count()).select_from(Project)) == 0
    assert db.get(Request, rid).status == "PUBLISHED"
    assert db.get(Proposal, pid).status == "SUBMITTED"
    assert balance_of(db, STUB_CLIENT_ID) == 50000
    assert count_transactions(db, "ESCROW_HOLD") == 0


def test_request_counts_proposals(client: TestClient, auth_headers: Callable) -> None:
    rid = funded_request()
    path = f"/api/v1/requests/{rid}"

    def proposal_count() -> int:
        return int(client.get(path, headers=auth_headers()).json()["data"]["proposalCount"])

    submitted = client.post(f"{path}/proposals", headers=auth_headers("BUILDER"), json=BODY)
    assert proposal_count() == 1
    client.post(
        f"/api/v1/proposals/{submitted.json()['data']['id']}/withdraw",
        headers=auth_headers("BUILDER"),
    )
    assert proposal_count() == 0


def test_selected_builder_can_still_view_the_assigned_request(
    client: TestClient, auth_headers: Callable
) -> None:
    rid = funded_request()
    pid = proposal(rid)

    assert client.post(f"/api/v1/proposals/{pid}/select", headers=auth_headers()).status_code == 200

    response = client.get(f"/api/v1/requests/{rid}", headers=auth_headers("BUILDER"))
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "ASSIGNED"
    assert response.json()["data"]["proposalCount"] == 1
