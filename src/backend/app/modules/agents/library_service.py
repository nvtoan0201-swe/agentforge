"""The builder's personal skill library. Used by `router.py` only."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.agents import errors, repository, rules
from app.modules.agents.config_schema import Skill
from app.modules.agents.models import Document, LibrarySkill
from app.modules.agents.schemas import LibrarySkillCreate, LibrarySkillOut
from app.shared.auth import CurrentUser
from app.shared.errors import AppError
from app.shared.storage import get_storage


class SkillLibraryService:
    def list_skills(self, db: Session, builder: CurrentUser) -> list[LibrarySkillOut]:
        rows = repository.list_library_skills(db, builder.id)
        documents = repository.list_skill_documents(db, [row.id for row in rows])
        return [
            _skill_out(db, row, [d for d in documents if d.library_skill_id == row.id])
            for row in rows
        ]

    def get_skill(self, db: Session, builder: CurrentUser, skill_id: UUID) -> LibrarySkillOut:
        row = _owned_skill(db, builder, skill_id)
        return _skill_out(db, row, repository.list_skill_documents(db, [row.id]))

    def save_skill(
        self, db: Session, builder: CurrentUser, body: LibrarySkillCreate
    ) -> LibrarySkillOut:
        """Copy a skill of a project draft, with its documents, into the library."""
        project = rules.builder_project(db, builder, body.project_id)
        agent = rules.ensure_agent(db, project.id)
        config = rules.stored_config(agent.draft_config)
        skill = next((s for s in config.skills if s.key == body.skill_key), None)
        if skill is None:
            raise AppError("NOT_FOUND")
        name = body.name or skill.name
        if repository.get_library_skill_by_name(db, builder.id, name) is not None:
            raise errors.skill_name_taken()
        sources = repository.get_documents(db, skill.document_ids)
        if len(sources) != len(skill.document_ids) or any(
            s.status != rules.READY or s.deleted_at is not None for s in sources
        ):
            raise errors.document_not_ready()
        row = LibrarySkill(
            builder_id=builder.id, name=name, when_to_use=skill.when_to_use, config={}
        )
        repository.add(db, row)
        copies = [
            rules.copy_document(db, source, uploaded_by=builder.id, library_skill_id=row.id)
            for source in sources
        ]
        stored = skill.model_copy(update={"document_ids": [copy.id for copy in copies]})
        row.config = stored.model_dump(mode="json", by_alias=True)
        repository.save(db)
        return _skill_out(db, row, copies)

    def delete_skill(self, db: Session, builder: CurrentUser, skill_id: UUID) -> None:
        """Projects that imported the skill keep their own copies of it and of its documents."""
        row = _owned_skill(db, builder, skill_id)
        storage_keys = [d.storage_key for d in repository.list_skill_documents(db, [row.id])]
        repository.delete(db, row)
        storage = get_storage()
        for key in storage_keys:
            storage.delete(key)


def _owned_skill(db: Session, builder: CurrentUser, skill_id: UUID) -> LibrarySkill:
    row = repository.get_library_skill(db, skill_id)
    if row is None or row.builder_id != builder.id:
        raise AppError("NOT_FOUND")
    return row


def _skill_out(db: Session, row: LibrarySkill, documents: list[Document]) -> LibrarySkillOut:
    return LibrarySkillOut(
        id=row.id,
        name=row.name,
        when_to_use=row.when_to_use,
        skill=Skill.model_validate(row.config),
        documents=rules.documents_out(db, documents),
        created_at=row.created_at,
    )
