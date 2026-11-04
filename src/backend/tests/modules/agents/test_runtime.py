"""`AgentService`, `KnowledgeService` and `AgentRuntime` on the database (modules.md, 5.4)."""

from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.agents.models import Agent, AgentVersion
from app.modules.agents.service import (
    ActionUse,
    AgentRuntime,
    AgentService,
    Citation,
    KnowledgeService,
    Turn,
)
from app.shared.ai.fake import FakeChatModel, FakeEmbedder
from app.shared.errors import AppError
from tests.modules.agents.helpers import CONTENT, action, config, create_document, skill


def _version(db: Session, project_id: UUID, data: dict[str, Any], number: int = 1) -> AgentVersion:
    agent = Agent(project_id=project_id, draft_config=data, latest_version_no=number)
    db.add(agent)
    db.flush()
    version = AgentVersion(
        agent_id=agent.id,
        version_no=number,
        config=data,
        status="SUBMITTED",
        submitted_at=datetime.now(UTC),
    )
    db.add(version)
    db.flush()
    return version


def test_search_uses_agent_documents_and_the_selected_skill_only(db: Session) -> None:
    project_id = uuid4()
    agent_doc = create_document(project_id=project_id, texts=["agent text"])
    skill_doc = create_document(project_id=project_id, texts=["skill text"])
    unused = create_document(project_id=project_id, texts=["unused text"])
    data = config(
        documentIds=[str(agent_doc.id)],
        skills=[skill(documentIds=[str(skill_doc.id)])],
    )
    version = _version(db, project_id, data)
    knowledge = KnowledgeService(FakeEmbedder())

    without_skill = knowledge.search(db, version.id, "skill text", None)
    with_skill = knowledge.search(db, version.id, "skill text", "billing")

    assert [c.document_id for c in without_skill] == [agent_doc.id]
    assert with_skill[0].content == "skill text"  # equal texts are closest
    assert {c.document_id for c in with_skill} == {agent_doc.id, skill_doc.id}
    assert unused.id not in {c.document_id for c in with_skill}


def test_search_respects_top_k(db: Session) -> None:
    project_id = uuid4()
    document = create_document(project_id=project_id, texts=[f"text {i}" for i in range(12)])
    version = _version(db, project_id, config(documentIds=[str(document.id)]))

    assert len(KnowledgeService(FakeEmbedder()).search(db, version.id, "text 3", None)) == 8
    assert len(KnowledgeService(FakeEmbedder()).search(db, version.id, "text 3", None, 3)) == 3


def test_runtime_answers_with_citations_and_mock_actions(db: Session) -> None:
    project_id = uuid4()
    document = create_document(project_id=project_id)
    no_parameters = action(key="check-slots", parameters=[])
    data = config(documentIds=[str(document.id)], apiActions=[no_parameters])
    version = _version(db, project_id, data)
    runtime = AgentRuntime(FakeChatModel(), KnowledgeService(FakeEmbedder()))

    answer = runtime.answer(
        db,
        version.id,
        [Turn("Hi", "Hello!")],
        "[action:check-slots] [handoff:medical-advice] Free slots?",
        "TEST",
    )

    assert answer.actions == [ActionUse("check-slots", {"slots": ["09:00", "14:30"]}, ok=True)]
    assert answer.citations == [Citation(document.id, document.file_name, 0, CONTENT.decode())]
    assert (answer.content, answer.handoff_key) == (
        "A nurse will contact you shortly.",
        "medical-advice",
    )


def test_live_mode_is_left_to_feature_009(db: Session) -> None:
    version = _version(db, uuid4(), config())

    with pytest.raises(NotImplementedError):
        AgentRuntime(FakeChatModel()).answer(db, version.id, [], "Hi", "LIVE")


def test_protocol_errors_become_ai_provider_error(db: Session) -> None:
    class SilentModel(FakeChatModel):
        def complete(self, messages: Any, response_format: Any = "text") -> Any:
            result = super().complete(messages, response_format)
            return type(result)(content="{}", data={"type": "nothing"})

    version = _version(db, uuid4(), config())

    with pytest.raises(AppError) as error:
        AgentRuntime(SilentModel(), KnowledgeService(FakeEmbedder())).answer(
            db, version.id, [], "Hi", "TEST"
        )

    assert error.value.code == "AI_PROVIDER_ERROR"


def test_agent_service_versions_and_files(db: Session) -> None:
    project_id = uuid4()
    agent_doc = create_document(project_id=project_id, file_name="hours.txt")
    skill_doc = create_document(project_id=project_id, file_name="prices.txt", deleted=True)
    data = config(documentIds=[str(agent_doc.id)], skills=[skill(documentIds=[str(skill_doc.id)])])
    version = _version(db, project_id, data)

    latest = AgentService().get_latest_version(db, project_id)
    files = AgentService().get_document_files(db, version.id)

    assert (latest.id, latest.version_no, latest.config.name) == (version.id, 1, data["name"])
    assert [(f.file_name, f.content) for f in files] == [
        ("hours.txt", CONTENT),
        ("prices.txt", CONTENT),  # soft-deleted documents stay in submitted versions
    ]
    with pytest.raises(AppError) as missing:
        AgentService().get_version(db, project_id, 2)
    assert missing.value.code == "NOT_FOUND"


def test_no_version_yet(db: Session) -> None:
    db.add(Agent(project_id=(project_id := uuid4()), draft_config=config()))
    db.flush()

    for pid in (project_id, uuid4()):
        with pytest.raises(AppError) as error:
            AgentService().get_latest_version(db, pid)
        assert error.value.code == "AGENT_NO_VERSION"
