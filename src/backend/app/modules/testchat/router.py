"""The eight endpoints of `testchat` (openapi.yaml, tag `testchat`; auth-and-permissions.md 3.3)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.modules.proposals.schemas import ProjectOut
from app.modules.testchat.schemas import (
    ChangeRequestInput,
    ChatMessageInput,
    ChatMessageOut,
    ChatSessionOut,
    ProjectNoteInput,
    ProjectNoteOut,
)
from app.modules.testchat.service import ChatService, DecisionService, NoteService
from app.shared.auth import CurrentUser, CurrentUserDep, limit_per_user, require_roles
from app.shared.db import get_db
from app.shared.pagination import Page, PageParams, page_params
from app.shared.rate_limit import AI_PER_USER
from app.shared.schemas import DataResponse

router = APIRouter(tags=["testchat"])
SessionDep = Annotated[Session, Depends(get_db, scope="function")]
PageDep = Annotated[PageParams, Depends(page_params)]
ClientDep = Annotated[CurrentUser, Depends(require_roles("CLIENT"))]
MemberDep = Annotated[CurrentUser, Depends(require_roles("CLIENT", "BUILDER"))]


@router.get(
    "/projects/{projectId}/chat/sessions",
    response_model=DataResponse[list[ChatSessionOut]],
    operation_id="listChatSessions",
)
def list_chat_sessions(
    projectId: UUID,  # noqa: N803  # path name from the contract
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[list[ChatSessionOut]]:
    return DataResponse(data=ChatService().list_sessions(db, user, projectId))


@router.post(
    "/projects/{projectId}/chat/sessions",
    status_code=201,
    response_model=DataResponse[ChatSessionOut],
    operation_id="openChatSession",
)
def open_chat_session(
    projectId: UUID,  # noqa: N803
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[ChatSessionOut]:
    return DataResponse(data=ChatService().open_session(db, user, projectId))


@router.get(
    "/projects/{projectId}/chat/sessions/{sessionId}/messages",
    response_model=DataResponse[list[ChatMessageOut]],
    operation_id="listChatMessages",
)
def list_chat_messages(
    projectId: UUID,  # noqa: N803
    sessionId: UUID,  # noqa: N803
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[list[ChatMessageOut]]:
    return DataResponse(data=ChatService().list_messages(db, user, projectId, sessionId))


@router.post(
    "/projects/{projectId}/chat/sessions/{sessionId}/messages",
    status_code=201,
    response_model=DataResponse[ChatMessageOut],
    operation_id="sendChatMessage",
    dependencies=[Depends(limit_per_user(AI_PER_USER))],
)
def send_chat_message(
    projectId: UUID,  # noqa: N803
    sessionId: UUID,  # noqa: N803
    body: ChatMessageInput,
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[ChatMessageOut]:
    """The request-wide session is used only by the auth dependency. It is committed here so no
    transaction stays open while the model answers; the service opens its own short units
    (research R2)."""
    db.commit()
    return DataResponse(data=ChatService().send(user, projectId, sessionId, body.content))


@router.post(
    "/projects/{projectId}/approve",
    response_model=DataResponse[ProjectOut],
    operation_id="approveProject",
)
def approve_project(
    projectId: UUID,  # noqa: N803
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[ProjectOut]:
    return DataResponse(data=DecisionService().approve(db, user, projectId))


@router.post(
    "/projects/{projectId}/request-changes",
    response_model=DataResponse[ProjectOut],
    operation_id="requestChanges",
)
def request_changes(
    projectId: UUID,  # noqa: N803
    body: ChangeRequestInput,
    user: ClientDep,
    db: SessionDep,
) -> DataResponse[ProjectOut]:
    return DataResponse(data=DecisionService().request_changes(db, user, projectId, body.feedback))


@router.get(
    "/projects/{projectId}/notes",
    response_model=Page[ProjectNoteOut],
    operation_id="listProjectNotes",
)
def list_project_notes(
    projectId: UUID,  # noqa: N803
    user: CurrentUserDep,
    db: SessionDep,
    page: PageDep,
) -> Page[ProjectNoteOut]:
    return NoteService().list_notes(db, user, projectId, page)


@router.post(
    "/projects/{projectId}/notes",
    status_code=201,
    response_model=DataResponse[ProjectNoteOut],
    operation_id="addProjectNote",
)
def add_project_note(
    projectId: UUID,  # noqa: N803
    body: ProjectNoteInput,
    user: MemberDep,
    db: SessionDep,
) -> DataResponse[ProjectNoteOut]:
    return DataResponse(data=NoteService().add_note(db, user, projectId, body.content))
