"""Search by meaning with the real multilingual embedding model (ADR-004).

The model is downloaded into FASTEMBED_CACHE_DIR on the first run (about 220 MB), like the seed.
"""

from datetime import UTC, datetime
from uuid import uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.agents.models import Agent, AgentVersion
from app.modules.agents.service import KnowledgeService
from app.shared.ai import get_embedder
from tests.modules.agents.helpers import config, create_document

PASSAGES = [
    "Giờ mở cửa: phòng khám mở cửa từ 8 giờ sáng đến 5 giờ chiều, từ thứ Hai đến thứ Bảy.",
    "Bảng giá: khám tổng quát 200.000 đồng, lấy cao răng 300.000 đồng.",
    "Parking: free parking is available behind the building for patients.",
    "Insurance: we accept most private health insurance plans and send the invoice directly.",
]


@pytest.mark.parametrize(
    ("question", "expected"),
    [
        ("Phòng khám làm việc lúc mấy giờ?", PASSAGES[0]),
        ("Do you take my health insurance?", PASSAGES[3]),
    ],
    ids=["vietnamese", "english"],
)
def test_a_question_finds_the_passage_with_the_same_meaning(
    db: Session, question: str, expected: str
) -> None:
    embedder = get_embedder()
    project_id = uuid4()
    document = create_document(project_id=project_id, texts=PASSAGES, embedder=embedder)
    agent = Agent(project_id=project_id, draft_config=config(), latest_version_no=1)
    db.add(agent)
    db.flush()
    version = AgentVersion(
        agent_id=agent.id,
        version_no=1,
        config=config(documentIds=[str(document.id)]),
        status="SUBMITTED",
        submitted_at=datetime.now(UTC),
    )
    db.add(version)
    db.flush()

    chunks = KnowledgeService(embedder).search(db, version.id, question, None, top_k=2)

    assert chunks[0].content == expected
