# Contract: Administration API (007)

**Source of truth**: `docs/analysis-and-design/api/openapi.yaml`, tag `admin`, and the `/templates` paths of tag `agents`. This file lists what 007 implements and the errors each endpoint must return; when it disagrees with `openapi.yaml`, `openapi.yaml` wins. All paths are under `/api/v1`. Envelopes, pagination and the error body follow `api-conventions.md`.

## Endpoints Implemented by `admin`

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| # | Method and path | Auth | Request | Success | Errors |
|---|---|---|---|---|---|
| 1 | `POST /projects/{projectId}/reports` | member (`get_current_user` + `ProjectService.require_member`) | `ReportInput` {`reason`, `description` 20–2,000} | 201 `{data: ViolationReport}` | 400 `VALIDATION_FAILED`; 404 `NOT_FOUND` (not a member or unknown project); 409 `REPORT_ALREADY_OPEN`, `PROJECT_INVALID_STATE` |
| 2 | `GET /admin/builders` | `require_roles("ADMIN")` | `page`, `pageSize`, `approvalStatus` | 200 `{data: BuilderProfile[], meta}` | 403 `FORBIDDEN` |
| 3 | `POST /admin/builders/{userId}/approve` | admin | — | 200 `{data: BuilderProfile}` | 403; 404 `NOT_FOUND` |
| 4 | `POST /admin/builders/{userId}/reject` | admin | — | 200 `{data: BuilderProfile}` | 403; 404; 409 `CONFLICT` (profile not `PENDING`) |
| 5 | `GET /admin/users` | admin | `page`, `pageSize`, `role`, `status`, `q` (≤ 100) | 200 `{data: Me[], meta}` | 403 |
| 6 | `POST /admin/users/{userId}/block` | admin | — | 200 `{data: Me}`; all refresh tokens revoked | 403; 404 |
| 7 | `POST /admin/users/{userId}/unblock` | admin | — | 200 `{data: Me}` | 403; 404 |
| 8 | `GET /admin/reports` | admin | `page`, `pageSize`, `status` | 200 `{data: ViolationReport[], meta}`, `OPEN` first, then newest | 403 |
| 9 | `POST /admin/reports/{reportId}/resolve` | admin | `ResolveInput` {`resolution`, `note` 1–2,000} | 200 `{data: ViolationReport}` | 400 `VALIDATION_FAILED`; 403; 404; 409 `REPORT_ALREADY_RESOLVED`, `PROJECT_INVALID_STATE`, `ESCROW_NOT_HELD` |
| 10 | `GET /admin/transactions` | admin | `page`, `pageSize`, `type`, `userId`, `projectId` | 200 `{data: Transaction[] (with user), meta}`, newest first; `user` is left out on platform rows (optional, not nullable in `openapi.yaml`) | 403 |

`ViolationReport`: `id`, `projectId`, `projectTitle`, `reporter` (`UserSummary`), `reason`, `description`, `status`, `resolution`, `resolutionNote`, `createdAt`, `resolvedAt`.

## Endpoints Used but Not Implemented by `admin`

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| Method and path | Owner | Used by page |
|---|---|---|
| `GET /templates?includeInactive=true` | `agents` | `/admin/templates` |
| `POST /templates` | `agents` | `/admin/templates` (errors `VALIDATION_FAILED`, `AGENT_CONFIG_INVALID`, `TEMPLATE_NAME_TAKEN`) |
| `PATCH /templates/{templateId}` | `agents` | `/admin/templates` (edit, `isActive` to deactivate or reactivate) |
| `GET /projects/{projectId}` | `proposals` | `/projects/:id/report` (project title and status before the form); `/admin/reports` (`priceCents`, named in the release and refund confirmation, because `ViolationReport` has no amount) |

## Service Interfaces Called (Python)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

Every method takes the request's `db` session and does not commit.

```python
# accounts (modules.md 5.1)
UserService.list_users(db, role, status, q, page, page_size) -> Page[UserAccount]
UserService.block_user(db, user_id) -> None            # revokes refresh tokens
UserService.unblock_user(db, user_id) -> None
UserService.get_me(db, user_id) -> MeOut
UserService.get_users(db, user_ids) -> dict[UUID, UserSummary]
BuilderService.set_approval(db, user_id, approved) -> None   # CONFLICT if rejecting a non-PENDING profile
BuilderService.list_builder_profiles(db, approval_status, page, page_size) -> Page[BuilderProfileOut]  # new (R2)
BuilderService.get_profile_for_viewer(db, viewer, user_id) -> BuilderProfileOut                      # viewer = the admin's CurrentUser

# proposals (modules.md 5.3)
ProjectService.require_member(db, project_id, user_id) -> ProjectSummary   # NOT_FOUND
ProjectService.get_project(db, project_id) -> ProjectSummary               # NOT_FOUND
ProjectService.get_project_titles(db, project_ids) -> dict[UUID, str]     # new (R1)
ProjectService.open_dispute(db, project_id) -> None                        # PROJECT_INVALID_STATE
ProjectService.resolve_dispute(db, project_id, outcome) -> None            # PROJECT_INVALID_STATE, ESCROW_NOT_HELD

# wallet (modules.md 5.6)
WalletService.list_all_transactions(db, filters, page, page_size) -> Page[Transaction]
```
