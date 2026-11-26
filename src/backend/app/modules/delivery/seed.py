import base64
import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy.orm import Session

from app.modules.agents.service import AgentService
from app.modules.delivery import repository
from app.modules.delivery.models import VisitorConversation, VisitorMessage
from app.modules.proposals.service import ProjectService
from app.shared.config import get_settings


def seed(db: Session) -> None:
    project_id = uuid5(NAMESPACE_URL, "agentforge:project:client1-builder2")
    project = ProjectService().get_project(db, project_id)
    version = AgentService().get_latest_version(db, project_id)
    key_id = uuid5(NAMESPACE_URL, "agentforge:deployment:client1-builder2")
    public_key = "agt_" + base64.urlsafe_b64encode(key_id.bytes).decode().rstrip("=")
    settings = get_settings()
    repository.insert_deployment_if_missing(
        db,
        project_id,
        project.client_id,
        version.id,
        public_key,
        min(200, settings.hosted_max_daily_limit),
    )
    deployment = repository.get_deployment_by_project(db, project_id, for_update=True)
    assert deployment is not None
    conversation_id = uuid5(NAMESPACE_URL, "agentforge:conversation:bakery-handoff")
    if db.get(VisitorConversation, conversation_id) is not None:
        return
    start = datetime.now(UTC) - timedelta(minutes=3)
    db.add(
        VisitorConversation(
            id=conversation_id,
            deployment_id=deployment.id,
            token_hash=hashlib.sha256(secrets.token_bytes(32)).hexdigest(),
            channel="WIDGET",
            parent_origin="https://lansbakery.vn",
            message_count=1,
            handoff_requested=True,
            created_at=start,
            last_message_at=start + timedelta(minutes=2),
        )
    )
    db.flush()
    dialogue = [
        ("USER", "Can you deliver my cake today?", False),
        ("AGENT", "Delivery orders must be placed one day ahead.", False),
        ("AGENT", "Please contact the bakery team for a same-day request.", True),
    ]
    for index, (role, content, handoff) in enumerate(dialogue):
        db.add(
            VisitorMessage(
                conversation_id=conversation_id,
                role=role,
                content=content,
                handoff=handoff,
                created_at=start + timedelta(minutes=index),
            )
        )
    db.flush()
