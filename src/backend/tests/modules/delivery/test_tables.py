from uuid import UUID, uuid4

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.modules.delivery import repository
from app.modules.delivery.models import Deployment, Review, VisitorConversation, VisitorMessage
from app.modules.proposals.service import ProjectService


def test_db_constraints(approved: UUID, db: Session) -> None:
    assert {"deployments", "visitor_messages", "visitor_conversations", "reviews"} <= set(
        inspect(db.connection()).get_table_names()
    )
    row = repository.get_deployment_by_project(db, approved)
    assert row
    project = ProjectService().get_project(db, approved)
    conversation = VisitorConversation(deployment_id=row.id, token_hash="digest", channel="LINK")
    db.add(conversation)
    db.flush()

    def message(role: str) -> VisitorMessage:
        return VisitorMessage(conversation_id=conversation.id, role=role, content="Hello")

    def review(rating: int) -> Review:
        return Review(
            project_id=approved,
            reviewer_id=project.client_id,
            reviewee_id=project.builder_id,
            rating=rating,
        )

    msg = message("USER")
    db.add_all([msg, review(4)])
    db.flush()
    assert msg.prompt_tokens is None and msg.completion_tokens is None
    for invalid in [
        Deployment(
            project_id=approved,
            agent_version_id=row.agent_version_id,
            client_id=row.client_id,
            public_key="other",
            daily_message_limit=1,
        ),
        VisitorConversation(deployment_id=row.id, token_hash="digest", channel="LINK"),
        VisitorConversation(deployment_id=row.id, token_hash="new", channel="OTHER"),
        message("OTHER"),
        review(4),
        Review(
            project_id=approved,
            reviewer_id=project.builder_id,
            reviewee_id=project.client_id,
            rating=6,
        ),
    ]:
        with pytest.raises(IntegrityError), db.begin_nested():
            db.add(invalid)
            db.flush()
    for field, value in [("status", "OTHER"), ("last_issue", "OTHER")]:
        with pytest.raises(IntegrityError), db.begin_nested():
            setattr(row, field, value)
            db.flush()
    # A different project ID avoids masking the public-key constraint with the project constraint.
    with pytest.raises(IntegrityError, match="uq_deployments_public_key"), db.begin_nested():
        db.add(
            Deployment(
                project_id=uuid4(),
                agent_version_id=row.agent_version_id,
                client_id=row.client_id,
                public_key=row.public_key,
                daily_message_limit=1,
            )
        )
        db.flush()
