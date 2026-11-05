"""Integration with accounts, requests, wallet and agent versions using their real services."""

from collections.abc import Callable
from uuid import UUID

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.seed import seed as seed_accounts
from app.modules.accounts.service import SEED_BUILDER2_ID, STUB_CLIENT_ID
from app.modules.agents.models import Agent, AgentVersion
from app.modules.agents.seed import seed as seed_agents
from app.modules.proposals.models import Project, Proposal
from app.modules.proposals.schemas import ProposalCreate
from app.modules.proposals.seed import PROJECT_APPROVED_ID, PROJECT_IN_PROGRESS_ID, seed
from app.modules.proposals.service import ProjectService, ProposalService
from app.modules.requests.seed import seed as seed_requests
from app.modules.wallet.seed import seed as seed_wallet
from app.shared.ai.fake import FakeEmbedder
from app.shared.auth import CurrentUser
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.errors import AppError
from app.shared.events import AgentVersionSubmitted, subscribe
from app.shared.pagination import PageParams
from tests.modules.proposals.helpers import BODY, funded_request, proposal, selected_project
from tests.modules.wallet.helpers import count_transactions, escrow_status


def test_actual_agent_submission_revision_and_approval(
    client: TestClient, auth_headers: Callable, db: Session
) -> None:
    pid = selected_project()
    path = f"/api/v1/projects/{pid}/agent"
    config = {"name": "Bakery assistant", "instructions": "Answer from the bakery documents."}
    for version in (1, 2):
        saved = client.put(
            f"{path}/draft", headers=auth_headers("BUILDER"), json={"config": config}
        )
        assert saved.status_code == 200, saved.text
        result = client.post(f"{path}/submit", headers=auth_headers("BUILDER"))
        assert result.status_code == 201, result.text
        assert result.json()["data"]["versionNo"] == version
        with session_scope() as session:
            project = session.get(Project, pid)
            agent = session.scalar(select(Agent).where(Agent.project_id == pid))
            assert project.latest_version_no == agent.latest_version_no == version
            if version == 1:
                ProjectService().request_changes(session, pid)
    with session_scope() as session:
        ProjectService().approve(session, pid)
    db.expire_all()
    assert db.get(Project, pid).status == "APPROVED"
    assert escrow_status(db, pid) == "RELEASED"
    statuses = list(db.scalars(select(AgentVersion.status).order_by(AgentVersion.version_no)))
    assert statuses == ["CHANGES_REQUESTED", "APPROVED"]


def test_agent_submission_event_failure_rolls_back_both_counters(
    client: TestClient, auth_headers: Callable, db: Session
) -> None:
    pid = selected_project()
    path = f"/api/v1/projects/{pid}/agent"
    assert (
        client.put(
            f"{path}/draft",
            headers=auth_headers("BUILDER"),
            json={"config": {"name": "Assistant", "instructions": "Be helpful."}},
        ).status_code
        == 200
    )

    def fail(session: Session, event: AgentVersionSubmitted) -> None:
        raise AppError("CONFLICT")

    subscribe(AgentVersionSubmitted, fail)
    result = client.post(f"{path}/submit", headers=auth_headers("BUILDER"))
    assert result.status_code == 409
    project = db.get(Project, pid)
    agent = db.scalar(select(Agent).where(Agent.project_id == pid))
    assert project.latest_version_no == agent.latest_version_no == 0
    assert project.status == "IN_PROGRESS"
    assert db.scalar(select(func.count()).select_from(AgentVersion)) == 0


def test_seed_twice_preserves_money_and_matching_versions(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = get_settings().model_copy(update={"seed_password": "TestSeedPassword123"})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)
    for _ in range(2):
        seed_accounts(db)
        seed_wallet(db)
        seed_requests(db)
        seed(db)
        seed_agents(db, FakeEmbedder())
    assert db.scalar(select(func.count()).select_from(Project)) == 2
    assert db.scalar(select(func.count()).select_from(Proposal)) == 3
    assert count_transactions(db, "ESCROW_HOLD") == 2
    assert count_transactions(db, "ESCROW_RELEASE") == 1
    assert count_transactions(db, "PLATFORM_FEE") == 1
    assert db.get(Project, PROJECT_APPROVED_ID).latest_version_no == 1
    assert db.get(Project, PROJECT_IN_PROGRESS_ID).latest_version_no == 0
    assert escrow_status(db, PROJECT_APPROVED_ID) == "RELEASED"
    assert escrow_status(db, PROJECT_IN_PROGRESS_ID) == "HELD"


def test_selection_rejects_competing_offer_and_bulk_sorts(
    db: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = get_settings().model_copy(update={"seed_password": "TestSeedPassword123"})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)
    with session_scope() as session:
        seed_accounts(session)
    rid = funded_request()
    pid = proposal(rid)
    with session_scope() as session:
        other = ProposalService().submit(
            session, rid, SEED_BUILDER2_ID, ProposalCreate(**{**BODY, "priceCents": 20000})
        )
        from app.modules.accounts.service import BuilderService

        original_cards = BuilderService.get_builder_cards
        calls: list[list[UUID]] = []

        def cards(self: BuilderService, session: Session, ids: list[UUID]):
            calls.append(ids)
            return original_cards(self, session, ids)

        monkeypatch.setattr(BuilderService, "get_builder_cards", cards)
        compared = ProposalService().compare(
            session,
            rid,
            CurrentUser(STUB_CLIENT_ID, "CLIENT"),
            "-priceCents",
            PageParams(page_size=1),
        )
        assert len(calls) == 1 and len(calls[0]) == 2
        assert compared.meta.total_items == 2
        assert compared.data[0].id == other.id
        ProposalService().select(session, pid, STUB_CLIENT_ID)
    assert db.get(Proposal, pid).status == "ACCEPTED"
    assert db.get(Proposal, other.id).status == "REJECTED"
