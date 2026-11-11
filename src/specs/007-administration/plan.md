# Implementation Plan: Marketplace Administration

**Branch**: `docs/AF-54-speckit-007` (implementation branches: `feat/AF-55-…` to `feat/AF-58-…`) | **Date**: 2026-11-09 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/007-administration/spec.md`

## Summary

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Feature 007 adds the `admin` module: ten endpoints (one for project members, nine for administrators), one new table (`violation_reports`) and six pages built from the approved boards. `admin` has almost no logic of its own. Builder approval, user blocking, project disputes, money movements and templates are performed by calling the owning modules' public services (`accounts`, `proposals`, `wallet`) or, for templates, the `agents` endpoints from the frontend. The only rules owned here are the violation report lifecycle: one open report per project, and each report resolved exactly once inside a single transaction that also changes the project and moves the money ([research.md](research.md) R4).

## Technical Context

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

**Language/Version**: Python 3.12 (backend); TypeScript with React 19 (frontend)

**Primary Dependencies**: FastAPI, Pydantic v2, SQLAlchemy 2, Alembic; React Router, TanStack Query, React Hook Form with Zod, Tailwind CSS and the board styles. No new packages.

**Storage**: PostgreSQL 16 (one new table, `violation_reports`)

**Testing**: pytest with httpx `TestClient` against the test database, including two-session concurrency tests; Vitest, React Testing Library and MSW for pages

**Target Platform**: Web application (modular monolith backend, single-page frontend), local Docker database

**Project Type**: Web application (`src/backend` + `src/frontend`)

**Performance Goals**: Admin lists return one page (default 20, max 100 rows) per request; no extra target beyond the general API conventions

**Constraints**: Contract-first (`openapi.yaml`); `admin` reads and writes only `violation_reports`; every money decision in one transaction with row locks; pages match their boards at 1440 px and work from 360 px

**Scale/Scope**: 10 endpoints, 1 table, 6 pages, 6 user stories, 26 functional requirements

## Constitution Check

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

*GATE: Must pass before Phase 0 research. Re-checked after Phase 1 design.*

| Principle | Gate | Pre-design | Post-design |
|---|---|---|---|
| I. Code Quality | Follow the patterns of the merged modules (`wallet`, `proposals`): router → service → repository; small functions | Pass | Pass |
| II. Security | Server-side validation of every body and query; no secrets | Pass | Pass |
| III. Testing | Tests for every endpoint, every error code and the forbidden case; concurrency tests for report and resolve | Pass | Pass |
| IV. Git Workflow | One branch and PR per Jira task (AF-55 to AF-58), Jira key in every commit | Pass | Pass |
| V. Documentation | English Markdown, Mermaid, attribution line under every heading | Pass | Pass |
| VI. Architecture | `admin` calls only `accounts`, `proposals`, `wallet` interfaces; never reads their tables; code only in `admin` folders | Pass | **Pass with prerequisite**: two small interface additions in `accounts` and `proposals` (R1, R2) go in a separate setup PR reviewed by their owners, as `conventions.md` 6.2 requires |
| VII. Technology Stack | No new library | Pass | Pass |
| VIII. API Contract | Exactly the ten endpoints and schemas of `openapi.yaml`; errors through `AppError` | Pass | Pass ([contracts/admin-api.md](contracts/admin-api.md)) |
| IX. Data | Alembic migration `admin: create violation_reports`; statuses from `state-machines.md`; one transaction and `FOR UPDATE` for resolve | Pass | Pass ([data-model.md](data-model.md)) |
| X. Auth | `require_roles("ADMIN")` on every `/admin/*` route; membership check for reports; forbidden test per endpoint | Pass | Pass |

No violation needs justification, so Complexity Tracking is empty.

## Project Structure

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

### Documentation (this feature)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```text
specs/007-administration/
├── spec.md
├── plan.md                 # this file
├── research.md             # R1–R6 decisions
├── data-model.md           # violation_reports and the services read through
├── quickstart.md           # validation guide and demo script
├── contracts/admin-api.md  # the ten endpoints and called interfaces
├── checklists/requirements.md
└── tasks.md                # created by /speckit-tasks
```

### Source Code (repository root: `src/`)

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

```text
backend/
├── app/modules/admin/
│   ├── models.py            # ViolationReport
│   ├── repository.py        # queries on violation_reports only
│   ├── schemas.py           # AF-56: ReportIn, ResolveIn, ViolationReportOut, AdminTransactionOut
│   ├── errors.py            # REPORT_ALREADY_OPEN, REPORT_ALREADY_RESOLVED (exist)
│   ├── router.py            # Setup: includes users_router and reports_router
│   ├── users_router.py      # AF-55: endpoints 2–7
│   ├── service.py           # AF-55: AdminBuilderService, AdminUserService
│   ├── reports_router.py    # AF-56: endpoints 1 and 8–10
│   ├── reports_service.py   # AF-56: ReportService, AdminTransactionService
│   └── seed.py              # stays empty (research R6)
├── app/modules/accounts/service.py    # Setup: list_builder_profiles (R2)
├── app/modules/proposals/service.py   # Setup: get_project_titles (R1)
├── migrations/versions/2026_11_09_0000-<rev>_admin_create_violation_reports.py
└── tests/modules/admin/
    ├── conftest.py                       # Setup
    ├── test_violation_reports_table.py   # AF-55
    ├── test_builders_api.py              # AF-55
    ├── test_users_api.py                 # AF-55
    ├── test_reports_api.py               # AF-56
    ├── test_resolve_api.py               # AF-56
    ├── test_report_concurrency.py        # AF-56
    ├── test_reports_service_unit.py      # AF-56
    └── test_transactions_api.py          # AF-56

frontend/
├── src/modules/admin/
│   ├── api.ts               # AF-57: builders, users, transactions hooks
│   ├── reportsApi.ts        # AF-58: report and resolve hooks
│   ├── templatesApi.ts      # AF-58: /templates hooks (agents endpoints)
│   ├── schemas.ts           # AF-58: Zod for report, resolve and template forms
│   ├── pages/
│   │   ├── AdminBuildersPage.tsx      + admin-builders.css      (AF-57)
│   │   ├── AdminUsersPage.tsx         + admin-users.css         (AF-57)
│   │   ├── AdminTransactionsPage.tsx  + admin-transactions.css  (AF-57)
│   │   ├── AdminReportsPage.tsx       + admin-reports.css       (AF-58)
│   │   ├── ReportViolationPage.tsx    + report.css              (AF-58)
│   │   └── AdminTemplatesPage.tsx     + admin-templates.css     (AF-58)
│   └── components/          # AF-58: ResolvePanel.tsx, TemplateForm.tsx
└── tests/modules/admin/      # one test file per page
```

**Structure Decision**: Web application with the existing modular layout. All new code stays in the `admin` folders. The only edits outside them are the two interface additions of the setup step and the update of `modules.md` Sections 5.1 and 5.3 in the same PR. The AF-55 assignee (M2) writes the setup step; M1 reviews the `proposals` part (M2 owns it) and M3 the `accounts` part. Routes and menu entries already exist; pages replace the placeholders.

## Implementation Approach

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

Four members build 007 in parallel (`tasks.md` phases AF-55 to AF-58). The `admin` router, service and API files are split per phase (see the tree above), so the phases share no source file; the only shared file is the `IMPLEMENTED_PAGES` list in `frontend/tests/app/router.test.tsx`.

1. **Setup (first PR of the AF-55 assignee, before the four phases):** interface additions R1 and R2, the router split and the test fixtures. The migration `admin: create violation_reports` and `models.py` follow in AF-55.
2. **AF-55 Backend users and builders:** endpoints 2–7. Router uses `require_roles("ADMIN")`; `service.py` calls `BuilderService` and `UserService`, then returns the fresh profile (`get_profile_for_viewer` with the admin as viewer) or `Me`.
3. **AF-56 Backend reports and transactions:** endpoints 1 and 8–10. Report: `require_member` → open-report check → insert in a savepoint (`IntegrityError` → `REPORT_ALREADY_OPEN`) → `open_dispute`. Resolve: lock report → `REPORT_ALREADY_RESOLVED` check → `resolve_dispute(outcome)` → set `RESOLVED`, `resolution`, `resolution_note`, `resolved_by`, `resolved_at`. Lists add `projectTitle` from `get_project_titles` and `reporter`/`user` from `UserService.get_users` (one call each per page).
4. **AF-57 Frontend builders, users, transactions:** boards `AdminBuilders`, `AdminUsers`, `AdminTransactions`, ported with `scripts/ui-port`; filters and page in the URL; `ConfirmDialog` for approve, reject, block, unblock.
5. **AF-58 Frontend reports, report form, templates:** boards `AdminReports`, `Report`, `AdminTemplates`, ported with `scripts/ui-port`; `ConfirmDialog` for release, refund, dismiss naming the amount (`priceCents` from `GET /projects/{projectId}`); template form maps `AGENT_CONFIG_INVALID` and `TEMPLATE_NAME_TAKEN` to fields.

Testing follows `docs/onboarding/code/007-admin.md` "Test bắt buộc": forbidden case for every `/admin/*` endpoint; `NOT_FOUND` for non-members; `REPORT_ALREADY_OPEN`; `PROJECT_INVALID_STATE` on an approved project; release, refund and dismiss with exact balances; double and concurrent resolve; refresh tokens revoked on block; unit tests with stubs of `ProjectService`, `UserService` and `WalletService`.

## Complexity Tracking

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

No constitution violations.
