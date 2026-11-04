"""Fixtures of the `agents` tests: documents are embedded with the deterministic fake embedder."""

from collections.abc import Callable
from dataclasses import replace
from uuid import UUID, uuid4

import pytest

from app.modules.agents import document_service
from app.modules.agents import service as agents_service
from app.modules.proposals.service import ProjectService, ProjectStatus
from app.shared.ai.fake import FakeEmbedder


@pytest.fixture(autouse=True)
def fake_embedder(monkeypatch: pytest.MonkeyPatch) -> FakeEmbedder:
    embedder = FakeEmbedder()
    monkeypatch.setattr(document_service, "get_embedder", lambda: embedder)
    monkeypatch.setattr(agents_service, "get_embedder", lambda: embedder)
    return embedder


@pytest.fixture
def project_id() -> UUID:
    return uuid4()


@pytest.fixture
def set_project_status(monkeypatch: pytest.MonkeyPatch) -> Callable[[ProjectStatus], None]:
    """Make the `proposals` stub report another project status."""

    def apply(status: ProjectStatus) -> None:
        original = ProjectService.get_project

        def get_project(self: ProjectService, db: object, project_id: UUID):  # type: ignore[no-untyped-def]
            return replace(original(self, db, project_id), status=status)  # type: ignore[arg-type]

        monkeypatch.setattr(ProjectService, "get_project", get_project)

    return apply
