"""Templates and the agent workspace of a project: draft, submitted versions and skill import.

Used by `router.py` only; other modules use the interfaces in `service.py`.
"""

from datetime import UTC, datetime
from typing import cast
from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents import errors, repository, rules
from app.modules.agents.config_schema import MAX_SKILLS, AgentConfig, Skill
from app.modules.agents.models import Agent, AgentTemplate
from app.modules.agents.models import AgentVersion as AgentVersionRow
from app.modules.agents.schemas import (
    DraftInput,
    TemplateInput,
    TemplateOut,
    TemplateUpdate,
    VersionOut,
    VersionStatus,
    VersionSummaryOut,
    WorkspaceOut,
)
from app.modules.proposals.service import ProjectService
from app.shared.auth import CurrentUser
from app.shared.errors import AppError, ErrorDetail
from app.shared.events import AgentVersionSubmitted, publish

SUBMITTED = "SUBMITTED"


class TemplateService:
    def list_templates(
        self, db: Session, user: CurrentUser, include_inactive: bool
    ) -> list[TemplateOut]:
        show_inactive = include_inactive and user.role == "ADMIN"
        rows = repository.list_templates(db, include_inactive=show_inactive)
        return [_template_out(row) for row in rows]

    def get_template(self, db: Session, user: CurrentUser, template_id: UUID) -> TemplateOut:
        return _template_out(_visible_template(db, user, template_id))

    def create_template(self, db: Session, admin: CurrentUser, body: TemplateInput) -> TemplateOut:
        config = _template_config(body.config)
        _require_free_template_name(db, body.name)
        row = AgentTemplate(
            name=body.name,
            description=body.description,
            config=config.to_json(),
            created_by=admin.id,
        )
        repository.add(db, row)
        return _template_out(row)

    def update_template(self, db: Session, template_id: UUID, body: TemplateUpdate) -> TemplateOut:
        row = repository.get_template(db, template_id)
        if row is None:
            raise AppError("NOT_FOUND")
        if body.config is not None:
            row.config = _template_config(body.config).to_json()
        if body.name is not None and body.name != row.name:
            _require_free_template_name(db, body.name, except_id=row.id)
            row.name = body.name
        if body.description is not None:
            row.description = body.description
        if body.is_active is not None:
            row.is_active = body.is_active
        repository.save(db)
        return _template_out(row)


class WorkspaceService:
    def get_workspace(self, db: Session, user: CurrentUser, project_id: UUID) -> WorkspaceOut:
        project = rules.viewable_project(db, user, project_id)
        agent = rules.ensure_agent(db, project.id)
        return _workspace_out(db, agent, include_draft=user.role != "CLIENT")

    def save_draft(
        self, db: Session, builder: CurrentUser, project_id: UUID, body: DraftInput
    ) -> WorkspaceOut:
        project = rules.builder_project(db, builder, project_id)
        rules.require_editable(project)
        agent = rules.ensure_agent(db, project.id, for_update=True)
        if body.template_id is not None:
            template = _visible_template(db, builder, body.template_id)
            config = rules.stored_config(template.config)
            agent.template_id = template.id
        else:
            config = rules.parse_config(body.config)
            rules.check_document_references(db, project.id, config, require_ready=False)
        agent.draft_config = config.to_json()
        repository.save(db)
        return _workspace_out(db, agent, include_draft=True)

    def submit_version(self, db: Session, builder: CurrentUser, project_id: UUID) -> VersionOut:
        """One transaction (state-machines.md, Section 4): lock the agent, validate, insert the
        version, mark the project submitted and publish `AgentVersionSubmitted`."""
        project = rules.builder_project(db, builder, project_id)
        agent = rules.ensure_agent(db, project.id, for_update=True)
        rules.require_editable(project)
        config = rules.stored_config(agent.draft_config)
        rules.require_complete(config)
        rules.check_document_references(db, project.id, config, require_ready=True)
        version = AgentVersionRow(
            agent_id=agent.id,
            version_no=agent.latest_version_no + 1,
            config=config.to_json(),
            status=SUBMITTED,
            submitted_at=datetime.now(UTC),
        )
        repository.add(db, version)
        agent.latest_version_no = version.version_no
        repository.save(db)
        ProjectService().mark_submitted(db, project.id)
        publish(db, AgentVersionSubmitted(project.id, version.id, version.version_no))
        return _version_out(project.id, version)

    def get_version(
        self, db: Session, user: CurrentUser, project_id: UUID, version_no: int
    ) -> VersionOut:
        project = rules.viewable_project(db, user, project_id)
        agent = repository.get_agent(db, project.id)
        version = repository.get_version(db, agent.id, version_no) if agent else None
        if version is None:
            raise AppError("NOT_FOUND")
        return _version_out(project.id, version)

    def import_skill(
        self, db: Session, builder: CurrentUser, project_id: UUID, library_skill_id: UUID
    ) -> WorkspaceOut:
        """Copy a library skill and its documents into the draft."""
        project = rules.builder_project(db, builder, project_id)
        rules.require_editable(project)
        agent = rules.ensure_agent(db, project.id, for_update=True)
        library_skill = repository.get_library_skill(db, library_skill_id)
        if library_skill is None or library_skill.builder_id != builder.id:
            raise AppError("NOT_FOUND")
        config = rules.stored_config(agent.draft_config)
        skill = Skill.model_validate(library_skill.config)
        _require_room_for_skill(config, skill)
        documents = repository.list_skill_documents(db, [library_skill.id])
        rules.require_document_room(db, project.id, len(documents))
        copies = {
            source.id: rules.copy_document(
                db, source, uploaded_by=builder.id, project_id=project.id
            ).id
            for source in documents
        }
        imported = skill.model_copy(
            update={"document_ids": [copies[d] for d in skill.document_ids if d in copies]}
        )
        config = config.model_copy(update={"skills": [*config.skills, imported]})
        agent.draft_config = AgentConfig.model_validate(config.to_json()).to_json()
        repository.save(db)
        return _workspace_out(db, agent, include_draft=True)


def _visible_template(db: Session, user: CurrentUser, template_id: UUID) -> AgentTemplate:
    """Administrators see every template; builders only active ones."""
    row = repository.get_template(db, template_id)
    if row is None or (user.role != "ADMIN" and not row.is_active):
        raise AppError("NOT_FOUND")
    return row


def _template_config(raw: object) -> AgentConfig:
    config = rules.parse_config(raw)
    rules.require_no_documents(config)
    return config


def _require_free_template_name(db: Session, name: str, except_id: UUID | None = None) -> None:
    existing = repository.get_template_by_name(db, name)
    if existing is not None and existing.id != except_id:
        raise errors.template_name_taken()


def _require_room_for_skill(config: AgentConfig, skill: Skill) -> None:
    if any(existing.key == skill.key for existing in config.skills):
        raise errors.config_invalid(
            [ErrorDetail("config.skills", f"the draft already has a skill with key {skill.key}")]
        )
    if len(config.skills) >= MAX_SKILLS:
        raise errors.config_invalid(
            [ErrorDetail("config.skills", f"an agent can have at most {MAX_SKILLS} skills")]
        )


def _template_out(row: AgentTemplate) -> TemplateOut:
    return TemplateOut(
        id=row.id,
        name=row.name,
        description=row.description,
        config=rules.stored_config(row.config),
        is_active=row.is_active,
        updated_at=row.updated_at,
    )


def _workspace_out(db: Session, agent: Agent, *, include_draft: bool) -> WorkspaceOut:
    versions = repository.list_versions(db, agent.id)
    return WorkspaceOut(
        project_id=agent.project_id,
        template_id=agent.template_id,
        draft_config=rules.stored_config(agent.draft_config) if include_draft else None,
        latest_version_no=agent.latest_version_no,
        versions=[_summary_out(version) for version in versions],
        updated_at=agent.updated_at,
    )


def _summary_out(row: AgentVersionRow) -> VersionSummaryOut:
    return VersionSummaryOut(
        version_no=row.version_no,
        status=cast(VersionStatus, row.status),
        submitted_at=row.submitted_at,
    )


def _version_out(project_id: UUID, row: AgentVersionRow) -> VersionOut:
    return VersionOut(
        id=row.id,
        project_id=project_id,
        version_no=row.version_no,
        status=cast(VersionStatus, row.status),
        submitted_at=row.submitted_at,
        config=rules.stored_config(row.config),
    )
