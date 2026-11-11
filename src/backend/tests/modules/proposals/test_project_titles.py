"""`ProjectService.get_project_titles`, called by `admin` for violation reports (007 R1)."""

from uuid import uuid4

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.modules.proposals.models import Project
from app.modules.proposals.service import ProjectService
from app.modules.requests.models import Request
from tests.modules.proposals.helpers import selected_project


def test_returns_the_request_title_and_leaves_out_unknown_ids(db: Session) -> None:
    project_id = selected_project()
    unknown = uuid4()

    titles = ProjectService().get_project_titles(db, [project_id, unknown])

    assert titles == {project_id: "Customer support assistant"}


def test_uses_the_fallback_for_an_empty_title(db: Session) -> None:
    project_id = selected_project()
    request_id = db.get(Project, project_id).request_id
    db.execute(update(Request).where(Request.id == request_id).values(title=None))

    assert ProjectService().get_project_titles(db, [project_id]) == {project_id: "Untitled request"}


def test_returns_nothing_for_no_ids(db: Session) -> None:
    assert ProjectService().get_project_titles(db, []) == {}
