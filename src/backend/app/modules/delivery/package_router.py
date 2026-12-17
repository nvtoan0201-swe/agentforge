"""Endpoint 10 of contracts/delivery-api.md: the client downloads the approved agent as a ZIP
(architecture.md, Section 5.2). The package is built on request and never stored."""

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, Path, Response
from sqlalchemy.orm import Session

from app.modules.agents.service import AgentService
from app.modules.delivery import errors
from app.modules.delivery.package.builder import build_package
from app.modules.proposals.service import ProjectService
from app.shared.auth import CurrentUserDep
from app.shared.config import get_settings
from app.shared.db import get_db
from app.shared.errors import AppError

router = APIRouter(tags=["delivery"])

DbDep = Annotated[Session, Depends(get_db, scope="function")]


@router.get(
    "/projects/{projectId}/package",
    operation_id="downloadPackage",
    response_class=Response,
    responses={200: {"content": {"application/zip": {}}, "description": "ZIP file"}},
)
def download_package(
    project_id: Annotated[UUID, Path(alias="projectId")], user: CurrentUserDep, db: DbDep
) -> Response:
    project = ProjectService().require_member(db, project_id, user.id)
    if project.client_id != user.id:
        raise AppError("NOT_FOUND")
    if project.status != "APPROVED":
        raise errors.package_not_available()
    agents = AgentService()
    version = agents.get_latest_version(db, project_id)
    package = build_package(
        version,
        agents.get_document_files(db, version.id),
        agents.get_knowledge_chunks(db, version.id),
        get_settings().embedding_model,
    )
    return Response(
        content=package.content,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{package.file_name}"'},
    )
