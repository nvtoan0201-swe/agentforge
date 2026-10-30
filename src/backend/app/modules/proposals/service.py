"""Public interface of `proposals` (modules.md, Section 5.3).

STUB - replaced by feature 005. Every project ID returns the same fixed project between the stub
client and the stub builder of `accounts`.
"""

from dataclasses import dataclass
from typing import Literal
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.service import STUB_BUILDER_ID, STUB_CLIENT_ID
from app.shared.errors import AppError

ProjectStatus = Literal[
    "IN_PROGRESS", "SUBMITTED", "REVISION_REQUESTED", "APPROVED", "CANCELLED", "DISPUTED"
]

STUB_REQUEST_ID = UUID("00000000-0000-4000-8000-000000000101")


@dataclass(frozen=True)
class ProjectSummary:
    id: UUID
    request_id: UUID
    client_id: UUID
    builder_id: UUID
    price_cents: int
    status: ProjectStatus
    revision_count: int


class ProjectService:
    def get_project(self, db: Session, project_id: UUID) -> ProjectSummary:
        return ProjectSummary(
            id=project_id,
            request_id=STUB_REQUEST_ID,
            client_id=STUB_CLIENT_ID,
            builder_id=STUB_BUILDER_ID,
            price_cents=150_000,
            status="IN_PROGRESS",
            revision_count=0,
        )

    def require_member(self, db: Session, project_id: UUID, user_id: UUID) -> ProjectSummary:
        project = self.get_project(db, project_id)
        if user_id not in (project.client_id, project.builder_id):
            raise AppError("NOT_FOUND")
        return project

    def mark_submitted(self, db: Session, project_id: UUID) -> None:
        self.get_project(db, project_id)

    def request_changes(self, db: Session, project_id: UUID) -> None:
        self.get_project(db, project_id)

    def approve(self, db: Session, project_id: UUID) -> None:
        self.get_project(db, project_id)

    def open_dispute(self, db: Session, project_id: UUID) -> None:
        self.get_project(db, project_id)

    def resolve_dispute(
        self, db: Session, project_id: UUID, outcome: Literal["RELEASE", "REFUND", "DISMISS"]
    ) -> None:
        self.get_project(db, project_id)
