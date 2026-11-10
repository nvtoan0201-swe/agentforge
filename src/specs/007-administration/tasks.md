---

description: "Task list for feature 007 Marketplace Administration"
---

# Tasks: Marketplace Administration

**Input**: Design documents from `specs/007-administration/` ([plan.md](plan.md), [spec.md](spec.md), [research.md](research.md), [data-model.md](data-model.md), [contracts/admin-api.md](contracts/admin-api.md), [quickstart.md](quickstart.md))

**Tests**: Required. `docs/onboarding/code/007-admin.md` ("Test bắt buộc") and constitution principles III and X ask for tests of every endpoint, every error code and every forbidden case.

**Organization**: After a short shared setup, the work is split into four phases that match four Jira tasks, so four members can work in parallel. Each task is labelled with the user story of [spec.md](spec.md) it serves.

All paths are relative to `src/`. Run backend commands in `src/backend` and frontend commands in `src/frontend`.

## Format: `[ID] [P?] [Story] Description`

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **[P]**: Can run in parallel with the other [P] tasks of the same phase (different files, no dependency on an unfinished task).
- **[USn]**: User story of `spec.md`: US1 builder approval, US2 user blocking, US3 report a violation, US4 resolve a report, US5 all transactions, US6 templates.

## File Ownership

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

A phase changes only the files listed for it. The shared `admin` files are split so that no two phases edit the same file.

| Phase | Owns |
|---|---|
| Setup | `backend/app/modules/proposals/service.py` (one method), `backend/app/modules/accounts/service.py` (one method), their tests, `docs/analysis-and-design/modules.md` 5.1 and 5.3, `backend/app/modules/admin/router.py`, empty `users_router.py` and `reports_router.py`, `backend/tests/modules/admin/__init__.py` and `conftest.py` |
| AF-55 | `backend/app/modules/admin/models.py`, the `admin:` migration, `service.py`, `users_router.py`, `backend/tests/modules/admin/test_violation_reports_table.py`, `test_builders_api.py`, `test_users_api.py` |
| AF-56 | `backend/app/modules/admin/repository.py`, `schemas.py`, `reports_service.py`, `reports_router.py`, `backend/tests/modules/admin/test_reports_api.py`, `test_resolve_api.py`, `test_report_concurrency.py`, `test_reports_service_unit.py`, `test_transactions_api.py` |
| AF-57 | `frontend/src/modules/admin/api.ts`, `pages/AdminBuildersPage.tsx`, `pages/AdminUsersPage.tsx`, `pages/AdminTransactionsPage.tsx` and their stylesheets, `frontend/tests/modules/admin/AdminBuildersPage.test.tsx`, `AdminUsersPage.test.tsx`, `AdminTransactionsPage.test.tsx` |
| AF-58 | `frontend/src/modules/admin/reportsApi.ts`, `templatesApi.ts`, `schemas.ts`, `components/ResolvePanel.tsx`, `components/TemplateForm.tsx`, `pages/AdminReportsPage.tsx`, `pages/ReportViolationPage.tsx`, `pages/AdminTemplatesPage.tsx` and their stylesheets, `frontend/tests/modules/admin/AdminReportsPage.test.tsx`, `ReportViolationPage.test.tsx`, `AdminTemplatesPage.test.tsx` |

**One shared exception besides the router registration**: `frontend/tests/app/router.test.tsx` lists implemented pages in `IMPLEMENTED_PAGES`. AF-57 adds only its three entries and AF-58 only its two menu entries (`/admin/reports`, `/admin/templates`); each adds one line per page and its own mock handlers, so a merge conflict, if any, is a two-line rebase.

---

## Phase 1: Setup (Shared, merged first)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

**Purpose**: Interface additions R1 and R2 ([research.md](research.md)) and the file split that lets four people work in parallel. Done by the AF-55 assignee (M2) as one small pull request before the AF-55 code, reviewed by M1 (also for `proposals`, which M2 owns) and M3 (`accounts`). The frontend phases can start before it is merged by using the Prism mock (`npm run mock`).

- [ ] T001 Add `ProjectService.get_project_titles(db, project_ids: list[UUID]) -> dict[UUID, str]` (unknown ids left out), using `RequestService().get_request(db, row.request_id)` and the fallback `"Untitled request"` exactly as `_outputs` builds `ProjectOut.title`; leave `ProjectSummary` and `get_project` unchanged, in backend/app/modules/proposals/service.py
- [ ] T002 [P] Add a test that `get_project_titles` returns the request title, the fallback for an empty title, and leaves out unknown ids, in backend/tests/modules/proposals/test_project_titles.py
- [ ] T003 Add `BuilderService.list_builder_profiles(db, approval_status: str | None, page: int, page_size: int) -> Page[BuilderProfileOut]` (same query as `list_builders`, mapped with `_to_builder_profile_out`), in backend/app/modules/accounts/service.py
- [ ] T004 [P] Add tests for `list_builder_profiles` (filter by `PENDING`, `APPROVED`, `REJECTED`, `None`; pagination; `BuilderProfileOut` fields) in backend/tests/modules/accounts/test_builder_profile_interface.py
- [ ] T005 [P] Document `ProjectService.get_project_titles` in Section 5.3, and `BuilderService.list_builder_profiles`, `BuilderService.get_profile_for_viewer` and `UserService.get_me` (all called by `admin`) in Section 5.1 of docs/analysis-and-design/modules.md (add your name to "Edited by")
- [ ] T006 Create backend/app/modules/admin/users_router.py and backend/app/modules/admin/reports_router.py, each with only `router = APIRouter(tags=["admin"])`, and make backend/app/modules/admin/router.py include both with `router.include_router(...)` (keep the exported name `router`, which `app/main.py` already registers)
- [ ] T007 [P] Create backend/tests/modules/admin/__init__.py (empty) and backend/tests/modules/admin/conftest.py with an `admin_headers` fixture and a `member_headers(project_id, role)` helper that reuse `tests/modules/accounts/helpers.py` (`create_user_row`, `bearer_for`) and `tests/modules/proposals/helpers.py` (`selected_project`)

**Checkpoint**: `uv run pytest` passes; `/api/v1/admin/*` still returns 404; the four phases can start.

---

## Phase 2: AF-55 Backend: violation_reports and user/builder admin

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Goal**: The `violation_reports` table exists, and administrators can list, approve and reject builders and list, block and unblock users (endpoints 2–7 of [contracts/admin-api.md](contracts/admin-api.md); guide Sections 7.1 and 7.2).

**Independent Test**: As admin, `GET /admin/builders?approvalStatus=PENDING` lists `builder3`; approving it returns `approvalStatus: APPROVED`. Blocking a client returns `status: BLOCKED`, and that client's refresh token no longer works. Every endpoint returns 403 `FORBIDDEN` for a client and a builder.

### Tests for AF-55

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- [ ] T008 [P] [US4] Test the table: migration upgrade and downgrade, the partial unique index (a second `OPEN` row for one project is rejected, a second row after the first is `RESOLVED` is allowed), and each `CHECK` (bad `reason`, `status`, `resolution`; `RESOLVED` without `resolution`), in backend/tests/modules/admin/test_violation_reports_table.py
- [ ] T009 [P] [US1] Test `GET /admin/builders` (filter by each `approvalStatus`, pagination meta, `BuilderProfile` fields), `POST /admin/builders/{userId}/approve` (from `PENDING` and from `REJECTED`), `POST /admin/builders/{userId}/reject` (from `PENDING`; 409 `CONFLICT` from `APPROVED`; 404 for an unknown user and for a client), and 403 `FORBIDDEN` for client and builder on all three, in backend/tests/modules/admin/test_builders_api.py
- [ ] T010 [P] [US2] Test `GET /admin/users` (`q` on part of email and display name, `role`, `status`, pagination, `q` longer than 100 characters → 400), `POST /admin/users/{userId}/block` (response `status: BLOCKED`; the user's refresh tokens are revoked; the blocked user's next request returns 403 `USER_BLOCKED`), `POST /admin/users/{userId}/unblock` (response `status: ACTIVE`; sign-in works again), blocking a client who has an `IN_PROGRESS` project leaves that project `IN_PROGRESS` (FR-009), 404 for an unknown user, and 403 `FORBIDDEN` for client and builder, in backend/tests/modules/admin/test_users_api.py

### Implementation for AF-55

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- [ ] T011 [US4] Write the `ViolationReport` model in backend/app/modules/admin/models.py with the columns of [data-model.md](data-model.md): `reason` "`NON_DELIVERY`, `POOR_QUALITY`, `ABUSE`, `OTHER`", `description` "20–2,000 characters", `status` "`OPEN`, `RESOLVED`", `resolution` "`RELEASE`, `REFUND`, `DISMISS`" (nullable), `resolution_note`, `resolved_by`, `resolved_at` (nullable), FKs to `projects.id` and `users.id`, the partial unique index on `(project_id)` where `status = 'OPEN'`, the index `(status, created_at)` and the open/resolved consistency `CHECK`
- [ ] T012 [US4] Write the migration `admin: create violation_reports` with `down_revision` set to the current head of `main` (`uv run alembic heads`; `0009` on 2026-11-09), matching T011 exactly, with a working `downgrade`, in backend/migrations/versions/2026_11_09_0000-<rev>_admin_create_violation_reports.py; check with `uv run alembic check`
- [ ] T013 [US1] Implement `AdminBuilderService.list_builders(db, approval_status, page, page_size)` (calls `list_builder_profiles`, T003), `approve(db, admin, user_id)` and `reject(db, admin, user_id)` in backend/app/modules/admin/service.py; approve and reject call `BuilderService.set_approval` then return `BuilderService.get_profile_for_viewer(db, admin, user_id)` with the admin's `CurrentUser`
- [ ] T014 [US2] Implement `AdminUserService.list_users(db, role, status, q, page, page_size)`, `block(db, user_id)` and `unblock(db, user_id)` in backend/app/modules/admin/service.py; block and unblock call `UserService.block_user` / `unblock_user` then return `UserService.get_me`
- [ ] T015 [US1] [US2] Add the six endpoints `GET /admin/builders`, `POST /admin/builders/{userId}/approve`, `POST /admin/builders/{userId}/reject`, `GET /admin/users`, `POST /admin/users/{userId}/block`, `POST /admin/users/{userId}/unblock` to backend/app/modules/admin/users_router.py, each with `Depends(require_roles("ADMIN"))`, `page_params`, query parameters typed as in `openapi.yaml` (`approvalStatus`, `role`, `status`, `q` with `max_length=100`), responses `Page[BuilderProfileOut]`, `DataResponse[BuilderProfileOut]`, `Page[MeOut]`, `DataResponse[MeOut]`

**Checkpoint**: T008–T010 pass; `tests/shared/test_route_auth.py` passes.

---

## Phase 3: AF-56 Backend: reports and transactions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Goal**: Members report violations and administrators resolve them with exactly-once money decisions, and administrators list all transactions (endpoints 1 and 8–10; guide Section 7.3; [research.md](research.md) R4).

**Independent Test**: Report the in-progress seed project as its client (201, project `DISPUTED`), resolve it with `REFUND` as admin (client +150,000 cents, project `CANCELLED`), resolve again (409 `REPORT_ALREADY_RESOLVED`). `GET /admin/transactions?type=ESCROW_REFUND` shows the refund line with its user.

**Dependency**: T011 and T012 from AF-55 (the model and migration). Write tests and the service against the model as soon as T011 is pushed.

### Tests for AF-56

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- [ ] T016 [P] [US3] Test `POST /projects/{projectId}/reports`: 201 for the client and for the builder of an `IN_PROGRESS`, `SUBMITTED` and `REVISION_REQUESTED` project, with the `ViolationReport` body (`projectTitle`, `reporter`, `status: OPEN`) and the project now `DISPUTED`; after a report, `POST /projects/{projectId}/cancel` by the client returns 409 `PROJECT_INVALID_STATE` (FR-015); 400 for a missing `reason`, a description of 19 and of 2,001 characters (20 and 2,000 accepted); 404 for a non-member and an unknown project; 409 `REPORT_ALREADY_OPEN` for a second report; 409 `PROJECT_INVALID_STATE` for `APPROVED` and `CANCELLED` projects, in backend/tests/modules/admin/test_reports_api.py
- [ ] T017 [P] [US4] Test `GET /admin/reports` (open first, then newest; `status` filter; pagination) and `POST /admin/reports/{reportId}/resolve`: `RELEASE` after a submitted version (builder +90%, platform +10%, project `APPROVED`), `RELEASE` without a submitted version (409 `PROJECT_INVALID_STATE`, report still `OPEN`, no money moved), `REFUND` (client +100%, project `CANCELLED`), `DISMISS` (no money, project back to its previous status); after each of release, refund and dismiss, the sum of all wallet balances plus all `HELD` escrows is unchanged (SC-002); the response has `resolution`, `resolutionNote`, `resolvedAt`; a second resolve → 409 `REPORT_ALREADY_RESOLVED`; missing or 2,001-character note → 400; unknown report → 404; 403 `FORBIDDEN` for client and builder, in backend/tests/modules/admin/test_resolve_api.py
- [ ] T018 [P] [US3] [US4] Test concurrency with two PostgreSQL sessions behind a barrier (reuse `run_concurrent_sessions` from tests/modules/accounts/helpers.py): two reports on one project → one 201 and one `REPORT_ALREADY_OPEN`; two resolves of one report → one success and one `REPORT_ALREADY_RESOLVED`, exactly one set of escrow transactions, in backend/tests/modules/admin/test_report_concurrency.py
- [ ] T019 [P] [US4] Unit-test `ReportService` with stubbed `ProjectService`, `UserService` and `WalletService`: the call order report → `require_member` → insert → `open_dispute`; resolve locks the report before calling `resolve_dispute`; an error from `resolve_dispute` leaves the report `OPEN`, in backend/tests/modules/admin/test_reports_service_unit.py
- [ ] T020 [P] [US5] Test `GET /admin/transactions`: newest first, filters `type`, `userId`, `projectId` alone and together, the `user` summary on user rows and no `user` key on platform rows (`projectId: null` still present), pagination, 403 for client and builder, in backend/tests/modules/admin/test_transactions_api.py

### Implementation for AF-56

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- [ ] T021 [P] [US3] [US4] Write queries on `violation_reports` only: `has_open_report(project_id)`, `insert_report(...)` inside `db.begin_nested()` translating `IntegrityError` on the partial unique index into `AppError(REPORT_ALREADY_OPEN, status=409, ...)`, `lock_report(report_id)` with `SELECT ... FOR UPDATE` and `populate_existing`, `list_reports(status, offset, limit)` ordered `status = 'OPEN'` first then `created_at DESC`, in backend/app/modules/admin/repository.py
- [ ] T022 [P] [US3] [US4] [US5] Write `ReportIn` (`reason` enum; `description` "minLength 20, maxLength 2000"), `ResolveIn` (`resolution` enum; `note` "minLength 1, maxLength 2000"), `ViolationReportOut` (fields of `ViolationReport`), `AdminTransactionOut` (wallet `Transaction` fields plus an optional `user: UserSummary`, left out of the JSON on platform rows because `openapi.yaml` does not allow `null` there; do not use a global `exclude_none`, which would also drop the required `projectId: null`) and the report `status` query enum, in backend/app/modules/admin/schemas.py
- [ ] T023 [US3] Implement `ReportService.report(db, project_id, reporter, body)`: `ProjectService.require_member` → open-report check (`REPORT_ALREADY_OPEN`) → insert `OPEN` → `ProjectService.open_dispute`, all in the request transaction, returning `ViolationReportOut` with `projectTitle` from `ProjectService.get_project_titles(db, [project_id])`, in backend/app/modules/admin/reports_service.py
- [ ] T024 [US4] Implement `ReportService.list_reports(db, status, page, page_size)` (one `UserService.get_users` call per page for reporters; one `ProjectService.get_project_titles` call per page for titles) and `ReportService.resolve(db, report_id, admin_id, body)`: `lock_report` (`NOT_FOUND`) → `status == 'OPEN'` else `REPORT_ALREADY_RESOLVED` (409) → `ProjectService.resolve_dispute(project_id, resolution)` → set `RESOLVED`, `resolution`, `resolution_note`, `resolved_by`, `resolved_at`, in backend/app/modules/admin/reports_service.py
- [ ] T025 [US5] Implement `AdminTransactionService.list_transactions(db, type, user_id, project_id, page, page_size)` calling `WalletService.list_all_transactions` with `TransactionFilter` and adding `user` from one `UserService.get_users` call, in backend/app/modules/admin/reports_service.py
- [ ] T026 [US3] [US4] [US5] Add `POST /projects/{projectId}/reports` (`get_current_user`, 201), `GET /admin/reports`, `POST /admin/reports/{reportId}/resolve` and `GET /admin/transactions` (all `require_roles("ADMIN")`, `page_params`, query types as in `openapi.yaml`) to backend/app/modules/admin/reports_router.py

**Checkpoint**: T016–T020 pass; quickstart scenarios 3–6 work through Swagger.

---

## Phase 4: AF-57 Frontend: builders, users, transactions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

**Goal**: `/admin/builders`, `/admin/users` and `/admin/transactions` replace their placeholders and match the boards `AdminBuilders`, `AdminUsers` and `AdminTransactions` (guide Section 7.4; `ui-design/README.md` Sections 3–6). Port each board with `src/frontend/scripts/ui-port` (see its README) to get the stylesheet and a JSX draft.

**Independent Test**: With the Prism mock or the AF-55/AF-56 backend, an admin approves a pending builder, blocks and unblocks a user, and filters transactions by type; each confirmation names the user; filters and page stay in the URL after reload.

### Tests for AF-57

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M3 - Nguyễn Thế Phát

- [x] T027 [P] [US1] Test the builders page with MSW: status tabs change the `approvalStatus` query and the URL; approve and reject open `ConfirmDialog` and call the endpoint; the 409 `CONFLICT` on reject shows a toast; empty and error states, in frontend/tests/modules/admin/AdminBuildersPage.test.tsx
- [x] T028 [P] [US2] Test the users page: search and role/status filters in the URL; block and unblock through `ConfirmDialog`; the row status updates; empty and error states, in frontend/tests/modules/admin/AdminUsersPage.test.tsx
- [x] T029 [P] [US5] Test the transactions page: type, user and project filters in the URL; signed amounts; platform rows without a user; pagination; empty and error states, in frontend/tests/modules/admin/AdminTransactionsPage.test.tsx

### Implementation for AF-57

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M3 - Nguyễn Thế Phát

- [x] T030 [US1] [US2] [US5] Write the query keys `["admin", ...]` and hooks `useAdminBuilders`, `useApproveBuilder`, `useRejectBuilder`, `useAdminUsers`, `useBlockUser`, `useUnblockUser`, `useAdminTransactions` on the shared `api` client, in frontend/src/modules/admin/api.ts
- [x] T031 [P] [US1] Build the builders page from board `AdminBuilders` (preview `docs/analysis-and-design/ui-design/previews/AdminBuilders.png`) with `ScreenHeader`, `StatusPill`, `Avatar` from `shared/ui/screen.tsx`, `ConfirmDialog`, and page styles scoped `.af .pg-adminbuilders`, in frontend/src/modules/admin/pages/AdminBuildersPage.tsx and frontend/src/modules/admin/pages/admin-builders.css
- [x] T032 [P] [US2] Build the users page from board `AdminUsers`, scoped `.af .pg-adminusers`, in frontend/src/modules/admin/pages/AdminUsersPage.tsx and frontend/src/modules/admin/pages/admin-users.css
- [x] T033 [P] [US5] Build the transactions page from board `AdminTransactions` with `Cents` for signed amounts, scoped `.af .pg-admintransactions`, in frontend/src/modules/admin/pages/AdminTransactionsPage.tsx and frontend/src/modules/admin/pages/admin-transactions.css
- [x] T034 [US1] [US2] [US5] Add `/admin/builders`, `/admin/users`, `/admin/transactions` with their page headings and mock handlers to `IMPLEMENTED_PAGES` in frontend/tests/app/router.test.tsx (shared exception, see File Ownership)

**Checkpoint**: T027–T029 pass; each page compared with its preview at 1440 px and checked at 360 px.

---

## Phase 5: AF-58 Frontend: reports, report form, templates

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

**Goal**: `/admin/reports`, `/projects/:id/report` and `/admin/templates` replace their placeholders and match the boards `AdminReports`, `Report` and `AdminTemplates` (guide Section 7.5). Port each board with `src/frontend/scripts/ui-port` (see its README) to get the stylesheet and a JSX draft.

**Independent Test**: A client files a report from the project's Report tab; the admin sees it first in the list, refunds it after a confirmation that names the amount, and the report shows as resolved. The admin creates a template, sees `TEMPLATE_NAME_TAKEN` on a duplicate name, and deactivates it.

### Tests for AF-58

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

- [x] T035 [P] [US3] Test the report form: reason and description validation (20–2,000 characters) before sending; success redirects to the project; 409 `REPORT_ALREADY_OPEN` and `PROJECT_INVALID_STATE` shown as messages; 404 shows not found, in frontend/tests/modules/admin/ReportViolationPage.test.tsx
- [x] T036 [P] [US4] Test the reports page: open reports first; status filter in the URL; the resolve panel requires a note; release, refund and dismiss open `ConfirmDialog` naming the project and the amount (`priceCents` from a mocked `GET /projects/{projectId}`); 409 `REPORT_ALREADY_RESOLVED`, `PROJECT_INVALID_STATE` and `ESCROW_NOT_HELD` shown without closing the report, in frontend/tests/modules/admin/AdminReportsPage.test.tsx
- [x] T037 [P] [US6] Test the templates page: list with inactive templates (`includeInactive=true`); create and edit; `TEMPLATE_NAME_TAKEN` on the name field; `AGENT_CONFIG_INVALID` details on their fields; deactivate and reactivate, in frontend/tests/modules/admin/AdminTemplatesPage.test.tsx

### Implementation for AF-58

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M3 - Nguyễn Thế Phát

- [x] T038 [P] [US3] [US4] Write hooks `useReportViolation`, `useAdminReports`, `useResolveReport` (invalidate `["admin"]`, `["projects"]` and `["wallet"]` after resolve), in frontend/src/modules/admin/reportsApi.ts
- [x] T039 [P] [US6] Write hooks `useAdminTemplates` (`includeInactive=true`), `useCreateTemplate`, `useUpdateTemplate` calling the `agents` `/templates` endpoints, in frontend/src/modules/admin/templatesApi.ts
- [x] T040 [P] [US3] [US4] [US6] Write Zod schemas: report form (`reason` enum; `description` "min 20, max 2000"), resolve form (`resolution` enum; `note` "min 1, max 2000"), template form (`name` "1–80", `description` "up to 500", `config`), in frontend/src/modules/admin/schemas.ts
- [x] T041 [US3] Build the report form from board `Report`, scoped `.af .pg-report`, with React Hook Form and `applyServerErrors`, in frontend/src/modules/admin/pages/ReportViolationPage.tsx and frontend/src/modules/admin/pages/report.css
- [x] T042 [US4] Build the resolve panel (decision, note, `ConfirmDialog` naming the project and the amount; `ViolationReport` has no amount, so read `priceCents` from `GET /projects/{projectId}`, which admins may call) in frontend/src/modules/admin/components/ResolvePanel.tsx
- [x] T043 [US4] Build the reports page from board `AdminReports`, scoped `.af .pg-adminreports`, using `ResolvePanel`, in frontend/src/modules/admin/pages/AdminReportsPage.tsx and frontend/src/modules/admin/pages/admin-reports.css
- [x] T044 [US6] Build the template form (name, description, a simple configuration editor, `applyServerErrors` for `AGENT_CONFIG_INVALID` and `TEMPLATE_NAME_TAKEN`) in frontend/src/modules/admin/components/TemplateForm.tsx
- [x] T045 [US6] Build the templates page from board `AdminTemplates`, scoped `.af .pg-admintemplates`, with activate and deactivate, in frontend/src/modules/admin/pages/AdminTemplatesPage.tsx and frontend/src/modules/admin/pages/admin-templates.css
- [x] T046 [US4] [US6] Add `/admin/reports` and `/admin/templates` with their page headings and mock handlers to `IMPLEMENTED_PAGES` in frontend/tests/app/router.test.tsx (shared exception, see File Ownership)

**Checkpoint**: T035–T037 pass; each page compared with its preview at 1440 px and checked at 360 px.

---

## Phase 6: Polish & Cross-Cutting

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Purpose**: Done by whoever merges last, after all four phases are on `main`.

- [ ] T047 Run every check in [quickstart.md](quickstart.md) (backend and frontend) on `main` and record the results in the last pull request
- [ ] T048 [P] Change the Report and Admin rows of Section 2 from "Todo" to "Done" in docs/analysis-and-design/ui-design/README.md
- [ ] T049 [P] Walk through the manual scenarios 1–7 of [quickstart.md](quickstart.md) and record the PA3 demo video (guide Section 7.6)

---

## Dependencies & Execution Order

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```mermaid
flowchart LR
    S[Setup T001-T007] --> A55[AF-55 T008-T015]
    S --> A56[AF-56 T016-T026]
    A55 -- T011, T012 model and migration --> A56
    S -. optional, mock works without it .-> A57[AF-57 T027-T034]
    S -. optional .-> A58[AF-58 T035-T046]
    A55 --> P[Polish T047-T049]
    A56 --> P
    A57 --> P
    A58 --> P
```

*Figure 1: Phase order. Frontend phases depend only on the contract, so they can start at once with the Prism mock.*

- **Setup** blocks the two backend phases (router split, interface additions, test fixtures).
- **AF-56** needs the model and migration of AF-55 (T011, T012); push those first.
- **AF-57 and AF-58** need only `openapi.yaml` and the Prism mock; they switch to the real backend when AF-55 and AF-56 are merged.
- Within a phase: tests first, then models and repository, then services, then routers or pages.

## Parallel Examples

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

```text
# Setup: T002, T004, T005, T007 together after T001 and T003
# AF-55: T008, T009, T010 together; then T011 → T012; T013 and T014 share service.py, so one after the other
# AF-56: T016–T020 together; T021 and T022 together; then T023 → T024 → T025 → T026
# AF-57: T027–T029 together; T030; then T031, T032, T033 together
# AF-58: T035–T037 together; T038, T039, T040 together; then T041, T042 → T043, T044 → T045
```

## Implementation Strategy

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **MVP for the PA3 demo**: Setup, AF-55 and AF-56 with the reports and builders pages (US1, US3, US4), which cover the demo script: approve a builder, report a project, refund it, check both wallets, block a user.
- **Incremental delivery**: merge each phase as soon as its checkpoint passes; the frontend phases switch from the mock to the merged backend without code changes because both follow `openapi.yaml`.
- **Do not run `/speckit-implement` on the whole file.** Each member implements only their phase.
