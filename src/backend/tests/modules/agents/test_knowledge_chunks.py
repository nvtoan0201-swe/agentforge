"""`AgentService.get_knowledge_chunks` (T051): every chunk of a version's documents with its
embedding, for `knowledge/index.json` of the package (research R6 of specs/009-delivery-reviews)."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.agents.models import Agent, AgentVersion
from app.modules.agents.service import AgentService
from app.shared.ai.fake import FakeEmbedder
from app.shared.ai.protocol import EMBEDDING_DIMENSIONS
from app.shared.errors import AppError
from tests.modules.agents.helpers import config, create_document, skill


def _version(db: Session, project_id: UUID, version_config: dict[str, Any]) -> UUID:
    agent = Agent(project_id=project_id, draft_config=config(), latest_version_no=1)
    db.add(agent)
    db.flush()
    version = AgentVersion(
        agent_id=agent.id,
        version_no=1,
        config=version_config,
        status="APPROVED",
        submitted_at=datetime.now(UTC),
    )
    db.add(version)
    db.flush()
    return version.id


def test_returns_the_agent_and_skill_chunks_with_their_embeddings(db: Session) -> None:
    project_id = uuid4()
    hours = create_document(project_id=project_id, texts=["Open 8:00-17:00.", "Closed on Sunday."])
    prices = create_document(project_id=project_id, texts=["A check-up costs $20."])
    version_id = _version(
        db,
        project_id,
        config(
            documentIds=[str(hours.id)],
            skills=[skill(documentIds=[str(prices.id)])],
        ),
    )

    chunks = AgentService().get_knowledge_chunks(db, version_id)

    assert [(c.document_id, c.chunk_index, c.content) for c in chunks] == [
        (hours.id, 0, "Open 8:00-17:00."),
        (hours.id, 1, "Closed on Sunday."),
        (prices.id, 0, "A check-up costs $20."),
    ]
    assert {c.file_name for c in chunks} == {"opening-hours.txt"}
    assert all(len(c.embedding) == EMBEDDING_DIMENSIONS for c in chunks)
    assert chunks[0].embedding == pytest.approx(FakeEmbedder().embed(["Open 8:00-17:00."])[0])


def test_leaves_out_documents_the_version_does_not_reference(db: Session) -> None:
    project_id = uuid4()
    used = create_document(project_id=project_id, texts=["Used passage."])
    create_document(project_id=project_id, texts=["Removed from the draft later."], deleted=True)
    create_document(project_id=uuid4(), texts=["Another project's passage."])
    version_id = _version(db, project_id, config(documentIds=[str(used.id)]))

    chunks = AgentService().get_knowledge_chunks(db, version_id)

    assert [c.content for c in chunks] == ["Used passage."]


def test_keeps_a_referenced_document_removed_after_submission(db: Session) -> None:
    project_id = uuid4()
    removed = create_document(project_id=project_id, texts=["Still in version 1."], deleted=True)
    version_id = _version(db, project_id, config(documentIds=[str(removed.id)]))

    chunks = AgentService().get_knowledge_chunks(db, version_id)

    assert [c.content for c in chunks] == ["Still in version 1."]


def test_a_version_without_documents_has_no_chunks(db: Session) -> None:
    version_id = _version(db, uuid4(), config())

    assert AgentService().get_knowledge_chunks(db, version_id) == []


def test_an_unknown_version_is_not_found(db: Session) -> None:
    with pytest.raises(AppError) as error:
        AgentService().get_knowledge_chunks(db, uuid4())

    assert error.value.code == "NOT_FOUND"
