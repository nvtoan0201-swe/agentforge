import base64
from uuid import NAMESPACE_URL, uuid5

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.accounts.seed import seed as accounts
from app.modules.agents.seed import seed as agents
from app.modules.delivery.models import Deployment, VisitorConversation, VisitorMessage
from app.modules.delivery.seed import seed
from app.modules.proposals.seed import PROJECT_APPROVED_ID
from app.modules.proposals.seed import seed as projects
from app.modules.requests.seed import seed as requests
from app.modules.wallet.seed import seed as wallet
from app.shared.ai.fake import FakeEmbedder
from app.shared.config import get_settings


def test_seed_twice(db: Session, monkeypatch: pytest.MonkeyPatch) -> None:
    from secrets import token_urlsafe

    settings = get_settings().model_copy(update={"seed_password": token_urlsafe(24)})
    monkeypatch.setattr("app.modules.accounts.seed.get_settings", lambda: settings)
    accounts(db)
    wallet(db)
    requests(db)
    projects(db)
    agents(db, FakeEmbedder())
    seed(db)
    seed(db)
    deployment = db.scalars(select(Deployment)).one()
    assert deployment.project_id == PROJECT_APPROVED_ID
    key_id = uuid5(NAMESPACE_URL, "agentforge:deployment:client1-builder2")
    assert deployment.public_key == "agt_" + base64.urlsafe_b64encode(key_id.bytes).decode().rstrip(
        "="
    )
    conversation = db.scalars(select(VisitorConversation)).one()
    assert conversation.handoff_requested and conversation.deployment_id == deployment.id
    assert db.scalar(select(func.count()).select_from(VisitorMessage)) == 3
