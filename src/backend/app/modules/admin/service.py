"""Builder approval and user blocking (feature 007, AF-55).

`admin` exposes no interface to other modules (modules.md, Section 5), so nothing here may be
imported by another module. Every change is made by the owning `accounts` service.
"""

from uuid import UUID

from sqlalchemy.orm import Session

from app.modules.accounts.schemas import ApprovalStatus, BuilderProfileOut, MeOut
from app.modules.accounts.service import BuilderService, Role, UserService, UserStatus
from app.shared.auth import CurrentUser
from app.shared.pagination import Page, PageParams


class AdminBuilderService:
    def list_builders(
        self, db: Session, approval_status: ApprovalStatus | None, page: PageParams
    ) -> Page[BuilderProfileOut]:
        return BuilderService().list_builder_profiles(
            db, approval_status, page.page, page.page_size
        )

    def approve(self, db: Session, admin: CurrentUser, user_id: UUID) -> BuilderProfileOut:
        BuilderService().set_approval(db, user_id, approved=True)
        return BuilderService().get_profile_for_viewer(db, admin, user_id)

    def reject(self, db: Session, admin: CurrentUser, user_id: UUID) -> BuilderProfileOut:
        BuilderService().set_approval(db, user_id, approved=False)
        return BuilderService().get_profile_for_viewer(db, admin, user_id)


class AdminUserService:
    def list_users(
        self,
        db: Session,
        role: Role | None,
        status: UserStatus | None,
        q: str | None,
        page: PageParams,
    ) -> Page[MeOut]:
        accounts = UserService().list_users(db, role, status, q, page.page, page.page_size)
        items = [MeOut.model_validate(account) for account in accounts.data]
        return Page[MeOut](data=items, meta=accounts.meta)

    def block(self, db: Session, user_id: UUID) -> MeOut:
        UserService().block_user(db, user_id)
        return UserService().get_me(db, user_id)

    def unblock(self, db: Session, user_id: UUID) -> MeOut:
        UserService().unblock_user(db, user_id)
        return UserService().get_me(db, user_id)
