"""Seed tests for `agents` (data-model.md, Section 6)."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.agents.models import (
    Agent,
    AgentTemplate,
    AgentVersion,
    Document,
    DocumentChunk,
)
from app.modules.agents.seed import (
    DOCUMENT_APPROVED_ID,
    PROJECT_APPROVED_ID,
    PROJECT_IN_PROGRESS_ID,
    seed,
)
from app.shared.ai.fake import FakeEmbedder
from app.shared.storage import get_storage


def _count(db: Session, model: type) -> int:
    return db.scalar(select(func.count()).select_from(model)) or 0


def test_seed_is_idempotent_and_matches_the_seed_table(db: Session) -> None:
    seed(db, FakeEmbedder())
    seed(db, FakeEmbedder())

    names = set(db.scalars(select(AgentTemplate.name)))
    agents = {a.project_id: a for a in db.scalars(select(Agent))}
    [version] = db.scalars(select(AgentVersion)).all()
    document = db.get(Document, DOCUMENT_APPROVED_ID)

    assert names == {"FAQ Assistant", "Customer Support Agent"}
    assert set(agents) == {PROJECT_IN_PROGRESS_ID, PROJECT_APPROVED_ID}
    assert agents[PROJECT_IN_PROGRESS_ID].latest_version_no == 0
    assert (version.agent_id, version.status) == (agents[PROJECT_APPROVED_ID].id, "APPROVED")
    assert version.config["documentIds"] == [str(DOCUMENT_APPROVED_ID)]
    assert document is not None and document.status == "READY"
    assert get_storage().exists(document.storage_key)
    assert _count(db, DocumentChunk) > 0
    assert _count(db, Document) == 1
