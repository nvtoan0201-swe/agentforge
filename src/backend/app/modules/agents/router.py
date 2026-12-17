"""Endpoints of `agents` (api/openapi.yaml, tag `agents`)."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, Path, Query, Response, UploadFile
from sqlalchemy.orm import Session

from app.modules.accounts.service import BuilderService
from app.modules.agents.document_service import DocumentService, process_document
from app.modules.agents.library_service import SkillLibraryService
from app.modules.agents.preview_service import AiKeyService, PreviewService
from app.modules.agents.schemas import (
    AiKeyInput,
    AiKeyOut,
    DocumentOut,
    DraftInput,
    LibrarySkillCreate,
    LibrarySkillOut,
    PreviewAnswerOut,
    PreviewInput,
    SkillImportInput,
    TemplateInput,
    TemplateOut,
    TemplateUpdate,
    VersionOut,
    WorkspaceOut,
)
from app.modules.agents.workspace_service import TemplateService, WorkspaceService
from app.shared.auth import (
    CurrentUser,
    CurrentUserDep,
    limit_per_user,
    require_approved_builder,
    require_roles,
)
from app.shared.db import get_db
from app.shared.errors import AppError
from app.shared.rate_limit import AI_PER_USER
from app.shared.schemas import DataResponse

router = APIRouter(tags=["agents"])

SessionDep = Annotated[Session, Depends(get_db, scope="function")]
AdminDep = Annotated[CurrentUser, Depends(require_roles("ADMIN"))]
BuilderDep = Annotated[CurrentUser, Depends(require_roles("BUILDER"))]
ApprovedBuilderDep = Annotated[CurrentUser, Depends(require_approved_builder)]
MemberDep = Annotated[CurrentUser, Depends(require_roles("CLIENT", "BUILDER"))]


def _require_template_viewer(user: CurrentUserDep, db: SessionDep) -> CurrentUser:
    """Approved builders and administrators (auth-and-permissions.md, Section 3.3)."""
    if user.role == "CLIENT":
        raise AppError("FORBIDDEN")
    if user.role == "BUILDER":
        BuilderService().require_approved_builder(db, user.id)
    return user


TemplateViewerDep = Annotated[CurrentUser, Depends(_require_template_viewer)]


# ------------------------------------------------------------------ templates


@router.get("/templates", response_model=DataResponse[list[TemplateOut]])
def list_templates(
    user: TemplateViewerDep,
    db: SessionDep,
    include_inactive: Annotated[bool, Query(alias="includeInactive")] = False,
) -> DataResponse[list[TemplateOut]]:
    return DataResponse(data=TemplateService().list_templates(db, user, include_inactive))


@router.post("/templates", status_code=201, response_model=DataResponse[TemplateOut])
def create_template(
    body: TemplateInput, admin: AdminDep, db: SessionDep
) -> DataResponse[TemplateOut]:
    return DataResponse(data=TemplateService().create_template(db, admin, body))


@router.get("/templates/{templateId}", response_model=DataResponse[TemplateOut])
def get_template(
    templateId: UUID,  # noqa: N803  # path name from the contract
    user: TemplateViewerDep,
    db: SessionDep,
) -> DataResponse[TemplateOut]:
    return DataResponse(data=TemplateService().get_template(db, user, templateId))


@router.patch("/templates/{templateId}", response_model=DataResponse[TemplateOut])
def update_template(
    templateId: UUID,  # noqa: N803  # path name from the contract
    body: TemplateUpdate,
    admin: AdminDep,
    db: SessionDep,
) -> DataResponse[TemplateOut]:
    return DataResponse(data=TemplateService().update_template(db, templateId, body))


# ------------------------------------------------------------------ agent workspace


@router.get("/projects/{projectId}/agent", response_model=DataResponse[WorkspaceOut])
def get_agent_workspace(
    projectId: UUID,  # noqa: N803  # path name from the contract
    user: CurrentUserDep,
    db: SessionDep,
) -> DataResponse[WorkspaceOut]:
    return DataResponse(data=WorkspaceService().get_workspace(db, user, projectId))


@router.put("/projects/{projectId}/agent/draft", response_model=DataResponse[WorkspaceOut])
def save_agent_draft(
    projectId: UUID,  # noqa: N803  # path name from the contract
    body: DraftInput,
    builder: BuilderDep,
    db: SessionDep,
) -> DataResponse[WorkspaceOut]:
    return DataResponse(data=WorkspaceService().save_draft(db, builder, projectId, body))


@router.post("/projects/{projectId}/agent/skills/import", response_model=DataResponse[WorkspaceOut])
def import_library_skill(
    projectId: UUID,  # noqa: N803  # path name from the contract
    body: SkillImportInput,
    builder: BuilderDep,
    db: SessionDep,
) -> DataResponse[WorkspaceOut]:
    workspace = WorkspaceService().import_skill(db, builder, projectId, body.library_skill_id)
    return DataResponse(data=workspace)


@router.post(
    "/projects/{projectId}/agent/submit", status_code=201, response_model=DataResponse[VersionOut]
)
def submit_agent_version(
    projectId: UUID,  # noqa: N803  # path name from the contract
    builder: BuilderDep,
    db: SessionDep,
) -> DataResponse[VersionOut]:
    return DataResponse(data=WorkspaceService().submit_version(db, builder, projectId))


@router.get(
    "/projects/{projectId}/agent/versions/{versionNo}", response_model=DataResponse[VersionOut]
)
def get_agent_version(
    projectId: UUID,  # noqa: N803  # path name from the contract
    versionNo: Annotated[int, Path(ge=1)],  # noqa: N803  # path name from the contract
    user: CurrentUserDep,
    db: SessionDep,
) -> DataResponse[VersionOut]:
    return DataResponse(data=WorkspaceService().get_version(db, user, projectId, versionNo))


@router.post(
    "/projects/{projectId}/agent/preview",
    response_model=DataResponse[PreviewAnswerOut],
    dependencies=[Depends(limit_per_user(AI_PER_USER))],
)
def preview_agent_draft(
    projectId: UUID,  # noqa: N803  # path name from the contract
    body: PreviewInput,
    builder: BuilderDep,
    db: SessionDep,
) -> DataResponse[PreviewAnswerOut]:
    return DataResponse(data=PreviewService().preview(db, builder, projectId, body))


# ------------------------------------------------------------------ builder AI key


@router.get("/builders/me/ai-key", response_model=DataResponse[AiKeyOut | None])
def get_builder_ai_key(
    builder: ApprovedBuilderDep, db: SessionDep
) -> DataResponse[AiKeyOut | None]:
    return DataResponse(data=AiKeyService().get_key(db, builder))


@router.put("/builders/me/ai-key", response_model=DataResponse[AiKeyOut])
def save_builder_ai_key(
    body: AiKeyInput, builder: ApprovedBuilderDep, db: SessionDep
) -> DataResponse[AiKeyOut]:
    return DataResponse(data=AiKeyService().save_key(db, builder, body))


@router.delete("/builders/me/ai-key", status_code=204)
def delete_builder_ai_key(builder: ApprovedBuilderDep, db: SessionDep) -> Response:
    AiKeyService().delete_key(db, builder)
    return Response(status_code=204)


# ------------------------------------------------------------------ documents


@router.get("/projects/{projectId}/documents", response_model=DataResponse[list[DocumentOut]])
def list_project_documents(
    projectId: UUID,  # noqa: N803  # path name from the contract
    user: MemberDep,
    db: SessionDep,
) -> DataResponse[list[DocumentOut]]:
    return DataResponse(data=DocumentService().list_documents(db, user, projectId))


@router.post(
    "/projects/{projectId}/documents", status_code=201, response_model=DataResponse[DocumentOut]
)
def upload_project_document(
    projectId: UUID,  # noqa: N803  # path name from the contract
    file: UploadFile,
    background: BackgroundTasks,
    user: MemberDep,
    db: SessionDep,
) -> DataResponse[DocumentOut]:
    document = DocumentService().upload_document(
        db, user, projectId, file.filename or "", file.file
    )
    background.add_task(process_document, document.id)
    return DataResponse(data=document)


@router.delete("/projects/{projectId}/documents/{documentId}", status_code=204)
def delete_project_document(
    projectId: UUID,  # noqa: N803  # path name from the contract
    documentId: UUID,  # noqa: N803  # path name from the contract
    user: MemberDep,
    db: SessionDep,
) -> Response:
    DocumentService().delete_document(db, user, projectId, documentId)
    return Response(status_code=204)


# ------------------------------------------------------------------ skill library


@router.get("/skills", response_model=DataResponse[list[LibrarySkillOut]])
def list_library_skills(
    builder: ApprovedBuilderDep, db: SessionDep
) -> DataResponse[list[LibrarySkillOut]]:
    return DataResponse(data=SkillLibraryService().list_skills(db, builder))


@router.post("/skills", status_code=201, response_model=DataResponse[LibrarySkillOut])
def save_skill_to_library(
    body: LibrarySkillCreate, builder: ApprovedBuilderDep, db: SessionDep
) -> DataResponse[LibrarySkillOut]:
    return DataResponse(data=SkillLibraryService().save_skill(db, builder, body))


@router.get("/skills/{skillId}", response_model=DataResponse[LibrarySkillOut])
def get_library_skill(
    skillId: UUID,  # noqa: N803  # path name from the contract
    builder: ApprovedBuilderDep,
    db: SessionDep,
) -> DataResponse[LibrarySkillOut]:
    return DataResponse(data=SkillLibraryService().get_skill(db, builder, skillId))


@router.delete("/skills/{skillId}", status_code=204)
def delete_library_skill(
    skillId: UUID,  # noqa: N803  # path name from the contract
    builder: ApprovedBuilderDep,
    db: SessionDep,
) -> Response:
    SkillLibraryService().delete_skill(db, builder, skillId)
    return Response(status_code=204)
