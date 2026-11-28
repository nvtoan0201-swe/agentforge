"""Public project lifecycle and proposal business rules. The caller owns the transaction."""

from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Literal, cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService, UserService
from app.modules.proposals import repository
from app.modules.proposals.models import Project, Proposal
from app.modules.proposals.schemas import (
    BuilderCardOut,
    ProjectOut,
    ProjectStatus,
    ProposalCreate,
    ProposalOut,
    ProposalSort,
    ProposalStatus,
    UserOut,
)
from app.modules.requests.service import RequestService
from app.modules.wallet.service import EscrowService
from app.shared.auth import CurrentUser
from app.shared.errors import AppError
from app.shared.events import ProjectApproved, ProjectChangesRequested, ProjectClosed, publish
from app.shared.pagination import Page, PageParams

# A project in these states never changes again (state-machines.md, Section 4).
CLOSED_PROJECT_STATUSES: tuple[ProjectStatus, ...] = ("APPROVED", "CANCELLED")


@dataclass(frozen=True)
class ProjectSummary:
    id: UUID
    request_id: UUID
    client_id: UUID
    builder_id: UUID
    price_cents: int
    status: ProjectStatus
    revision_count: int


def conflict(code: str, message: str) -> AppError:
    return AppError(code, status=409, message=message)


def require_state(project: Project, *states: str) -> None:
    if project.status not in states:
        raise conflict(
            "PROJECT_INVALID_STATE", "The project cannot perform this action in its current state."
        )


def project_row(db: Session, project_id: UUID, *, lock: bool = False) -> Project:
    row = repository.get_project(db, project_id, lock=lock)
    if row is None:
        raise AppError("NOT_FOUND")
    return row


def proposal_row(db: Session, proposal_id: UUID, *, lock: bool = False) -> Proposal:
    row = repository.get_proposal(db, proposal_id, lock=lock)
    if row is None:
        raise AppError("NOT_FOUND")
    return row


def require_active(row: Proposal) -> None:
    if row.status != "SUBMITTED":
        raise conflict("PROPOSAL_NOT_ACTIVE", "This proposal is no longer available.")


class ProjectService:
    def get_project(self, db: Session, project_id: UUID, *, lock: bool = False) -> ProjectSummary:
        """With `lock`, the project row stays locked until the caller's transaction ends, so no
        project transition can run in between."""
        row = project_row(db, project_id, lock=lock)
        return ProjectSummary(
            row.id,
            row.request_id,
            row.client_id,
            row.builder_id,
            row.price_cents,
            cast(ProjectStatus, row.status),
            row.revision_count,
        )

    def require_member(self, db: Session, project_id: UUID, user_id: UUID) -> ProjectSummary:
        project = self.get_project(db, project_id)
        if user_id not in (project.client_id, project.builder_id):
            raise AppError("NOT_FOUND")
        return project

    def get_project_titles(self, db: Session, project_ids: list[UUID]) -> dict[UUID, str]:
        """The request title of each project, as in `ProjectOut.title`; unknown ids are left out."""
        rows = repository.projects_by_ids(db, project_ids)
        return {
            row.id: RequestService().get_request(db, row.request_id).title or "Untitled request"
            for row in rows
        }

    def mark_submitted(self, db: Session, project_id: UUID) -> None:
        row = project_row(db, project_id, lock=True)
        require_state(row, "IN_PROGRESS", "REVISION_REQUESTED")
        row.status = "SUBMITTED"
        row.latest_version_no += 1
        db.flush()

    def request_changes(self, db: Session, project_id: UUID) -> None:
        row = project_row(db, project_id, lock=True)
        require_state(row, "SUBMITTED")
        if row.revision_count >= 2:
            raise conflict(
                "REVISION_LIMIT_REACHED", "A project can have at most two revision requests."
            )
        row.revision_count += 1
        row.status = "REVISION_REQUESTED"
        db.flush()
        publish(db, ProjectChangesRequested(row.id, row.revision_count))

    def approve(self, db: Session, project_id: UUID) -> None:
        row = project_row(db, project_id, lock=True)
        require_state(row, "SUBMITTED")
        self._approve(db, row)

    def open_dispute(self, db: Session, project_id: UUID) -> None:
        row = project_row(db, project_id, lock=True)
        require_state(row, "IN_PROGRESS", "SUBMITTED", "REVISION_REQUESTED")
        row.status_before_dispute = row.status
        row.status = "DISPUTED"
        db.flush()

    def resolve_dispute(
        self, db: Session, project_id: UUID, outcome: Literal["RELEASE", "REFUND", "DISMISS"]
    ) -> None:
        row = project_row(db, project_id, lock=True)
        require_state(row, "DISPUTED")
        previous = row.status_before_dispute
        if outcome == "RELEASE" and previous in ("SUBMITTED", "REVISION_REQUESTED"):
            self._approve(db, row)
        elif outcome == "REFUND":
            self._refund(db, row)
        elif outcome == "DISMISS" and previous in (
            "IN_PROGRESS",
            "SUBMITTED",
            "REVISION_REQUESTED",
        ):
            row.status = previous
            row.status_before_dispute = None
            db.flush()
        else:
            raise conflict(
                "PROJECT_INVALID_STATE", "This dispute cannot be resolved with that outcome."
            )

    def cancel(self, db: Session, project_id: UUID, client_id: UUID) -> ProjectOut:
        row = project_row(db, project_id, lock=True)
        if row.client_id != client_id:
            raise AppError("NOT_FOUND")
        if row.latest_version_no > 0:
            raise conflict(
                "PROJECT_ALREADY_SUBMITTED", "The builder has already submitted a version."
            )
        require_state(row, "IN_PROGRESS")
        self._refund(db, row)
        return self._outputs(db, [row])[0]

    def detail(self, db: Session, project_id: UUID, user: CurrentUser) -> ProjectOut:
        if user.role != "ADMIN":
            self.require_member(db, project_id, user.id)
        return self._outputs(db, [project_row(db, project_id)])[0]

    def list_projects(
        self, db: Session, user: CurrentUser, status: ProjectStatus | None, page: PageParams
    ) -> Page[ProjectOut]:
        rows, total = repository.projects(
            db, None if user.role == "ADMIN" else user.id, status, page.offset, page.page_size
        )
        return Page.build(self._outputs(db, rows), total, page)

    def _approve(self, db: Session, row: Project) -> None:
        EscrowService().release(db, row.id)
        row.status = "APPROVED"
        row.status_before_dispute = None
        row.approved_at = datetime.now(UTC)
        db.flush()
        publish(db, ProjectApproved(row.id, row.client_id, row.builder_id))
        publish(db, ProjectClosed(row.id, "APPROVED"))

    def _refund(self, db: Session, row: Project) -> None:
        EscrowService().refund(db, row.id)
        row.status = "CANCELLED"
        row.status_before_dispute = None
        row.cancelled_at = datetime.now(UTC)
        db.flush()
        publish(db, ProjectClosed(row.id, "CANCELLED"))

    def _outputs(self, db: Session, rows: list[Project]) -> list[ProjectOut]:
        users = UserService().get_users(
            db, list({uid for row in rows for uid in (row.client_id, row.builder_id)})
        )
        result = []
        for row in rows:
            request = RequestService().get_request(db, row.request_id)
            result.append(
                ProjectOut(
                    id=row.id,
                    request_id=row.request_id,
                    title=request.title or "Untitled request",
                    client=UserOut.model_validate(users[row.client_id]),
                    builder=UserOut.model_validate(users[row.builder_id]),
                    price_cents=row.price_cents,
                    status=cast(ProjectStatus, row.status),
                    revision_count=row.revision_count,
                    revisions_left=2 - row.revision_count,
                    latest_version_no=row.latest_version_no,
                    has_open_report=row.status == "DISPUTED",
                    created_at=row.created_at,
                    approved_at=row.approved_at,
                    cancelled_at=row.cancelled_at,
                )
            )
        return result


class ProposalService:
    def submit(
        self, db: Session, request_id: UUID, builder_id: UUID, body: ProposalCreate
    ) -> ProposalOut:
        BuilderService().require_approved_builder(db, builder_id)
        # Locks the published request first, so the duplicate check below is serialised; a
        # rejected submission rolls the count back with the transaction.
        RequestService().add_proposal(db, request_id)
        if repository.proposal_for_builder(db, request_id, builder_id) is not None:
            raise conflict(
                "PROPOSAL_ALREADY_SUBMITTED", "You have already sent a proposal for this request."
            )
        row = Proposal(request_id=request_id, builder_id=builder_id, **body.model_dump())
        db.add(row)
        db.flush()
        return self._outputs(db, [row])[0]

    def withdraw(self, db: Session, proposal_id: UUID, builder_id: UUID) -> ProposalOut:
        # Lock the request before the proposal, in the same order as `select`.
        candidate = proposal_row(db, proposal_id)
        if candidate.builder_id != builder_id:
            raise AppError("NOT_FOUND")
        require_active(candidate)
        RequestService().remove_proposal(db, candidate.request_id)
        row = proposal_row(db, proposal_id, lock=True)
        require_active(row)
        row.status = "WITHDRAWN"
        db.flush()
        return self._outputs(db, [row])[0]

    def select(self, db: Session, proposal_id: UUID, client_id: UUID) -> ProjectOut:
        # Read only to find the request. All writers serialize on request before proposal.
        candidate = proposal_row(db, proposal_id)
        request = RequestService().get_request(db, candidate.request_id)
        if request.client_id != client_id:
            raise AppError("NOT_FOUND")
        RequestService().require_published(db, request.id)
        row = proposal_row(db, proposal_id, lock=True)
        require_active(row)
        project = Project(
            request_id=request.id,
            proposal_id=row.id,
            client_id=client_id,
            builder_id=row.builder_id,
            price_cents=row.price_cents,
        )
        db.add(project)
        db.flush()  # Escrow's project FK must resolve inside this same transaction.
        EscrowService().hold(db, project.id, client_id, row.builder_id, row.price_cents)
        RequestService().mark_assigned(db, request.id, row.builder_id)
        row.status = "ACCEPTED"
        db.flush()
        repository.reject_open(db, request.id, except_id=row.id)
        return ProjectService()._outputs(db, [project])[0]

    def compare(
        self, db: Session, request_id: UUID, user: CurrentUser, sort: ProposalSort, page: PageParams
    ) -> Page[ProposalOut]:
        request = RequestService().get_request(db, request_id)
        if user.role != "ADMIN" and request.client_id != user.id:
            raise AppError("NOT_FOUND")
        # Ratings belong to accounts. Fetch cards once, sort the entire set before pagination.
        items = self._outputs(db, repository.request_proposals(db, request_id))
        field = sort.lstrip("-")
        if field == "builderRating":
            items.sort(key=lambda item: item.builder.rating_avg, reverse=sort.startswith("-"))
        elif field == "priceCents":
            items.sort(key=lambda item: item.price_cents, reverse=sort.startswith("-"))
        else:
            items.sort(key=lambda item: item.created_at, reverse=sort.startswith("-"))
        return Page.build(items[page.offset : page.offset + page.page_size], len(items), page)

    def mine(
        self, db: Session, builder_id: UUID, status: ProposalStatus | None, page: PageParams
    ) -> Page[ProposalOut]:
        rows, total = repository.mine(db, builder_id, status, page.offset, page.page_size)
        return Page.build(self._outputs(db, rows), total, page)

    def _outputs(self, db: Session, rows: list[Proposal]) -> list[ProposalOut]:
        cards = BuilderService().get_builder_cards(db, list({row.builder_id for row in rows}))
        requests = {
            rid: RequestService().get_request(db, rid) for rid in {row.request_id for row in rows}
        }
        return [
            ProposalOut(
                id=row.id,
                request_id=row.request_id,
                request_title=requests[row.request_id].title or "Untitled request",
                builder=BuilderCardOut.model_validate(cards[row.builder_id]),
                cover_letter=row.cover_letter,
                price_cents=row.price_cents,
                estimated_days=row.estimated_days,
                status=cast(ProposalStatus, row.status),
                created_at=row.created_at,
            )
            for row in rows
        ]
