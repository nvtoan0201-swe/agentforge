"""Public endpoints of hosted agents (openapi.yaml, tag `public`; contracts/delivery-api.md
endpoints 6 to 9). No auth dependency, no cookie: visitors are anonymous, and every route is under
`/api/v1/public/` (auth-and-permissions.md, Sections 3.4 and 4.1)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Path
from sqlalchemy.orm import Session

from app.modules.delivery.chat_service import VisitorChatService
from app.modules.delivery.models import Deployment, VisitorConversation
from app.modules.delivery.public_deps import get_deployment_by_public_key, get_visitor_conversation
from app.modules.delivery.schemas import (
    ConversationStartedOut,
    ConversationStartInput,
    PublicAgentOut,
    VisitorMessageInput,
    VisitorMessageOut,
)
from app.shared.db import get_db
from app.shared.rate_limit import (
    PUBLIC_CHAT_PER_CONVERSATION,
    PUBLIC_CHAT_PER_IP,
    limit_per_conversation,
    limit_per_ip,
)
from app.shared.schemas import DataResponse

router = APIRouter(prefix="/public/agents", tags=["public"])

DbDep = Annotated[Session, Depends(get_db, scope="function")]
DeploymentDep = Annotated[Deployment, Depends(get_deployment_by_public_key)]
ConversationDep = Annotated[VisitorConversation, Depends(get_visitor_conversation)]


@router.get(
    "/{publicKey}", response_model=DataResponse[PublicAgentOut], operation_id="getPublicAgent"
)
def get_public_agent(deployment: DeploymentDep, db: DbDep) -> DataResponse[PublicAgentOut]:
    return DataResponse(data=VisitorChatService().public_agent(db, deployment))


@router.post(
    "/{publicKey}/conversations",
    status_code=201,
    response_model=DataResponse[ConversationStartedOut],
    operation_id="startVisitorConversation",
    dependencies=[Depends(limit_per_ip(PUBLIC_CHAT_PER_IP))],
)
def start_visitor_conversation(
    body: ConversationStartInput, deployment: DeploymentDep, db: DbDep
) -> DataResponse[ConversationStartedOut]:
    return DataResponse(data=VisitorChatService().start(db, deployment, body))


@router.get(
    "/{publicKey}/conversations/{conversationId}/messages",
    response_model=DataResponse[list[VisitorMessageOut]],
    operation_id="listVisitorMessages",
)
def list_visitor_messages(
    conversation: ConversationDep, db: DbDep
) -> DataResponse[list[VisitorMessageOut]]:
    return DataResponse(data=VisitorChatService().history(db, conversation))


@router.post(
    "/{publicKey}/conversations/{conversationId}/messages",
    status_code=201,
    response_model=DataResponse[VisitorMessageOut],
    operation_id="sendVisitorMessage",
    dependencies=[
        Depends(limit_per_ip(PUBLIC_CHAT_PER_IP)),
        Depends(limit_per_conversation(PUBLIC_CHAT_PER_CONVERSATION)),
    ],
)
def send_visitor_message(
    public_key: Annotated[str, Path(alias="publicKey")],
    conversation_id: Annotated[UUID, Path(alias="conversationId")],
    body: VisitorMessageInput,
    token: Annotated[str | None, Header(alias="X-Conversation-Token")] = None,
) -> DataResponse[VisitorMessageOut]:
    """No request-wide session: the service opens its own short units so that no transaction is
    open while the model answers (research R2)."""
    answer = VisitorChatService().send(public_key, conversation_id, token, body.content)
    return DataResponse(data=answer)
