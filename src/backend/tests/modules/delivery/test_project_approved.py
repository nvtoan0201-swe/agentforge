import re
from uuid import UUID

import pytest
from sqlalchemy import func, select

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.agents.service import AgentService
from app.modules.delivery import events, repository
from app.modules.delivery.models import Deployment
from app.modules.proposals.service import ProjectService
from app.shared.config import get_settings
from app.shared.db import session_scope
from app.shared.events import ProjectApproved


@pytest.mark.parametrize("dispute", [False, True])
def test_approval_creates_deployment_in_transaction(
    submitted: UUID, dispute: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    maximum = 50 if dispute else 1000
    monkeypatch.setattr(
        events,
        "get_settings",
        lambda: get_settings().model_copy(update={"hosted_max_daily_limit": maximum}),
    )
    with session_scope() as db:
        projects = ProjectService()
        if dispute:
            projects.open_dispute(db, submitted)
            projects.resolve_dispute(db, submitted, "RELEASE")
        else:
            projects.approve(db, submitted)
        row = repository.get_deployment_by_project(db, submitted)
        assert row is not None
        assert row.agent_version_id == AgentService().get_latest_version(db, submitted).id
        assert row.client_id == STUB_CLIENT_ID
        assert row.status == "ACTIVE" and row.daily_message_limit == min(maximum, 200)
        assert row.welcome_message == "Hi! How can I help you?" and row.allowed_origins == []
        assert re.fullmatch(r"agt_[A-Za-z0-9_-]{22}", row.public_key)
        key = row.public_key
        events.create_deployment(db, ProjectApproved(submitted, STUB_CLIENT_ID, STUB_BUILDER_ID))
        assert db.scalar(select(func.count()).select_from(Deployment)) == 1
        assert repository.get_deployment_by_public_key(db, key) is row


def test_deployment_failure_rolls_back_approval(
    submitted: UUID, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(*args: object) -> None:
        raise RuntimeError("deployment failed")

    monkeypatch.setattr(repository, "insert_deployment_if_missing", fail)
    with pytest.raises(RuntimeError, match="deployment failed"), session_scope() as db:
        ProjectService().approve(db, submitted)
    with session_scope() as db:
        assert ProjectService().get_project(db, submitted).status == "SUBMITTED"
        assert repository.get_deployment_by_project(db, submitted) is None
