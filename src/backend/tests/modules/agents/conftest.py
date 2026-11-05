"""Fixtures of the `agents` tests: documents are embedded with the deterministic fake embedder."""

from collections.abc import Callable
from dataclasses import replace
from uuid import UUID, uuid4

import pytest
from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.modules.agents import document_service
from app.modules.agents import service as agents_service
from app.modules.proposals.service import ProjectService, ProjectStatus, ProjectSummary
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


@pytest.fixture(autouse=True)
def project_contract_double(monkeypatch: pytest.MonkeyPatch) -> None:
    """Keep agents' isolated scenarios independent of the now-real proposals service.

    These tests previously relied on the production skeleton returning a fixed summary for any
    UUID. Real project/version/escrow integration lives in proposals/test_integration.py.
    """

    def get_project(self: ProjectService, db: Session, project_id: UUID) -> ProjectSummary:
        return ProjectSummary(
            id=project_id,
            request_id=UUID("00000000-0000-4000-8000-000000000101"),
            client_id=STUB_CLIENT_ID,
            builder_id=STUB_BUILDER_ID,
            price_cents=150_000,
            status="IN_PROGRESS",
            revision_count=0,
        )

    def mark_submitted(self: ProjectService, db: Session, project_id: UUID) -> None:
        self.get_project(db, project_id)

    monkeypatch.setattr(ProjectService, "get_project", get_project)
    monkeypatch.setattr(ProjectService, "mark_submitted", mark_submitted)
