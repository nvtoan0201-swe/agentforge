from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService, UserService
from app.modules.agents.service import AgentService
from app.modules.delivery import errors, repository
from app.modules.delivery.events import new_public_key
from app.modules.delivery.models import Deployment, Review
from app.modules.delivery.schemas import (
    DeploymentOut,
    DeploymentUpdate,
    ReviewInput,
    ReviewMember,
    ReviewOut,
    VisitorConversationOut,
    VisitorMessageOut,
)
from app.modules.proposals.service import ProjectService
from app.shared.auth import CurrentUser
from app.shared.config import get_settings
from app.shared.errors import AppError, ErrorDetail
from app.shared.pagination import Page, PageParams


class DeploymentService:
    def _owned(
        self, db: Session, project_id: UUID, user: CurrentUser, *, lock: bool = False
    ) -> Deployment:
        project = ProjectService().require_member(db, project_id, user.id)
        if project.client_id != user.id or project.status != "APPROVED":
            raise AppError("NOT_FOUND")
        row = repository.get_deployment_by_project(db, project_id, for_update=lock)
        if row is None:
            raise AppError("NOT_FOUND")
        return row

    def _output(self, db: Session, row: Deployment) -> DeploymentOut:
        settings = get_settings()
        base = settings.public_app_url.rstrip("/")
        version_numbers = AgentService().get_version_numbers(db, [row.agent_version_id])
        return DeploymentOut.model_validate(
            {
                "id": row.id,
                "project_id": row.project_id,
                "version_no": version_numbers[row.agent_version_id],
                "status": row.status,
                "public_key": row.public_key,
                "chat_url": f"{base}/a/{row.public_key}",
                "widget_snippet": (
                    f'<script src="{base}/widget.js" data-agent="{row.public_key}" async></script>'
                ),
                "welcome_message": row.welcome_message,
                "allowed_origins": row.allowed_origins,
                "daily_message_limit": row.daily_message_limit,
                "total_answers": row.total_answers,
                "answers_today": row.answers_today
                if row.usage_date == datetime.now(UTC).date()
                else 0,
                "total_charged_cents": row.total_charged_cents,
                "answer_price_cents": settings.hosted_answer_price_cents,
                "last_issue": row.last_issue,
                "last_issue_at": row.last_issue_at,
                "created_at": row.created_at,
            }
        )

    def get(self, db: Session, project_id: UUID, user: CurrentUser) -> DeploymentOut:
        return self._output(db, self._owned(db, project_id, user))

    def update(
        self, db: Session, project_id: UUID, user: CurrentUser, body: DeploymentUpdate
    ) -> DeploymentOut:
        row = self._owned(db, project_id, user, lock=True)
        maximum = min(get_settings().hosted_max_daily_limit, 1000)
        if body.daily_message_limit is not None and body.daily_message_limit > maximum:
            raise AppError(
                "VALIDATION_FAILED",
                details=[ErrorDetail("dailyMessageLimit", f"Maximum is {maximum}.")],
            )
        for key, value in body.model_dump(exclude_unset=True).items():
            setattr(row, key, value)
        db.flush()
        return self._output(db, row)

    def rotate_key(self, db: Session, project_id: UUID, user: CurrentUser) -> DeploymentOut:
        row = self._owned(db, project_id, user, lock=True)
        row.public_key = new_public_key()
        db.flush()
        return self._output(db, row)

    def list_conversations(
        self,
        db: Session,
        project_id: UUID,
        user: CurrentUser,
        handoff: bool | None,
        page: PageParams,
    ) -> Page[VisitorConversationOut]:
        row = self._owned(db, project_id, user)
        items, total = repository.page_conversations(db, row.id, handoff, page)
        return Page.build(
            [VisitorConversationOut.model_validate(item) for item in items], total, page
        )

    def list_messages(
        self, db: Session, project_id: UUID, user: CurrentUser, conversation_id: UUID
    ) -> list[VisitorMessageOut]:
        row = self._owned(db, project_id, user)
        messages = repository.list_messages(db, row.id, conversation_id)
        if messages is None:
            raise AppError("NOT_FOUND")
        return [VisitorMessageOut.model_validate(msg) for msg in messages]


class ReviewService:
    def _outputs(self, db: Session, rows: list[Review]) -> list[ReviewOut]:
        ids = {member for row in rows for member in (row.reviewer_id, row.reviewee_id)}
        members = UserService().get_users(db, list(ids))
        return [
            ReviewOut(
                id=row.id,
                project_id=row.project_id,
                rating=row.rating,
                comment=row.comment,
                created_at=row.created_at,
                reviewer=ReviewMember.model_validate(members[row.reviewer_id]),
                reviewee=ReviewMember.model_validate(members[row.reviewee_id]),
            )
            for row in rows
        ]

    def write(
        self, db: Session, project_id: UUID, user: CurrentUser, body: ReviewInput
    ) -> ReviewOut:
        project = ProjectService().require_member(db, project_id, user.id)
        if project.status != "APPROVED":
            raise errors.package_not_available()
        is_client = user.id == project.client_id
        reviewee = project.builder_id if is_client else project.client_id
        row = repository.insert_review(db, project_id, user.id, reviewee, body.rating, body.comment)
        if row is None:
            raise AppError(
                errors.REVIEW_ALREADY_SUBMITTED, 409, "You already reviewed this project."
            )
        if is_client:
            BuilderService().record_rating(db, reviewee, body.rating)
        return self._outputs(db, [row])[0]

    def project_reviews(self, db: Session, project_id: UUID, user: CurrentUser) -> list[ReviewOut]:
        if user.role == "ADMIN":
            ProjectService().get_project(db, project_id)
        else:
            ProjectService().require_member(db, project_id, user.id)
        return self._outputs(db, repository.project_reviews(db, project_id))

    def user_reviews(self, db: Session, user_id: UUID, page: PageParams) -> Page[ReviewOut]:
        UserService().get_user(db, user_id)
        rows, total = repository.user_reviews(db, user_id, page)
        return Page.build(self._outputs(db, rows), total, page)
