# Research: Marketplace Administration (007)

**Feature**: [spec.md](spec.md) | **Plan**: [plan.md](plan.md) | **Date**: 2026-11-09

## Scope of This Research

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The stack, module layout, tables, endpoints and state machines are fixed by the design documents, so no technology choice is open. The research compared the fixed contract (`openapi.yaml`, tag `admin`) with the public interfaces that are already merged in `accounts`, `proposals`, `wallet` and `agents`, and with the frontend building blocks. Four gaps were found (R1–R4). Each has a decision below; R1 and R2 need small interface changes in modules that `admin` does not own, so they are planned as a shared setup step reviewed by the owners (conventions.md Section 6.2).

## R1. Project title in a violation report

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- **Finding**: `ViolationReport` requires `projectTitle`. `ProjectService.get_project` returns `ProjectSummary` without a title, and `admin` may not call `requests` (modules.md Section 4), where the title lives.
- **Decision**: Add `ProjectService.get_project_titles(db, project_ids: list[UUID]) -> dict[UUID, str]` to `proposals/service.py`. It returns the request title of each project, the same way `proposals` already builds `ProjectOut.title` ("Untitled request" when empty). `admin` calls it once per report list page and once when a report is created. Update `modules.md` Section 5.3 in the same pull request. The change is written by M2 (owner of `proposals`), so M1 reviews it.
- **Rationale**: The title belongs to the project's owner. A separate method keeps `get_project` unchanged, so its existing callers (for example `agents/rules.py`) do not pay an extra `requests` lookup, and the report list asks for every title of a page in one call.
- **Alternatives considered**: Add `title` to `ProjectSummary` (every `get_project` call would also read the request); store a title snapshot in `violation_reports` (not in `data-model.md` 3.7, and the title could drift); let `admin` call `RequestService` (forbidden dependency); return the project id only (breaks the contract).

## R2. Builder profiles in the admin list and after approve or reject

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- **Finding**: `GET /admin/builders`, `POST /admin/builders/{userId}/approve` and `/reject` return `BuilderProfile` (with `bio`, `portfolio`, `approvalStatus`, `updatedAt`). `BuilderService.list_builders` returns `BuilderCard` and `set_approval` returns nothing.
- **Decision**: Add one read method to `BuilderService` that returns the existing `BuilderProfileOut`: `list_builder_profiles(approval_status, page, page_size) -> Page[BuilderProfileOut]`. After approve or reject, `admin` calls `set_approval` and then the existing `get_profile_for_viewer(db, viewer, user_id)` with the administrator's own `CurrentUser` from `require_roles("ADMIN")`, which already returns every profile to an admin. Document `list_builder_profiles` and `get_profile_for_viewer` in `modules.md` Section 5.1. Reviewer: M3 (owner of `accounts`).
- **Rationale**: Keeps every builder query inside `accounts`; `admin` never reads `builder_profiles`. Reusing `get_profile_for_viewer` avoids a second new method.
- **Alternatives considered**: A new `get_builder_profile(user_id)` (duplicates `get_profile_for_viewer`); calling `get_profile_for_viewer` once per row for the list (one query per builder); returning `BuilderCard` (breaks the contract).

## R3. User rows after block and unblock

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- **Finding**: Block and unblock return `Me`; `UserService.block_user` and `unblock_user` return nothing.
- **Decision**: After the change, `admin` calls the existing `UserService.get_me(user_id)`, which already returns the `Me` fields. No code change; the setup step documents `get_me` as called by `admin` in `modules.md` Section 5.1.
- **Rationale**: Reuses merged code. `block_user` already revokes every refresh token, which covers FR-008.

## R4. Concurrency and "applied exactly once"

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Report**: Check for an open report, insert the report inside a savepoint, then call `ProjectService.open_dispute`, which locks the project row. Two concurrent reports both pass the first check, but the partial unique index on `(project_id) WHERE status = 'OPEN'` makes the second insert fail once the first commits; the integrity error is translated to `REPORT_ALREADY_OPEN` (409). The savepoint keeps the outer transaction usable for that translation.
- **Resolve**: Lock the report row with `SELECT ... FOR UPDATE`, then check `status = 'OPEN'` (`REPORT_ALREADY_RESOLVED`, 409), then call `ProjectService.resolve_dispute(project_id, outcome)`, which locks the project and the escrow and moves money through `EscrowService`. The second of two concurrent requests waits on the report lock and then sees `RESOLVED`.
- **Errors passed through unchanged**: `PROJECT_INVALID_STATE` (release without a submitted version, or wrong project status) and `ESCROW_NOT_HELD`. Any error rolls back the whole request transaction, so the report stays `OPEN` (FR-021).
- **Alternatives considered**: An idempotency key from the browser (not in the contract); application-level locks (do not work across processes).

## R5. Frontend building blocks

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

- **Decision**: Build each page from its board (`AdminBuilders`, `AdminUsers`, `AdminReports`, `AdminTemplates`, `AdminTransactions`, `Report`) with `shared/ui/screen.tsx`, `page.tsx`, `mascot.tsx` and `styles/board.css`, plus one stylesheet per board scoped `.af .pg-<board>`. Confirmation uses the existing `ConfirmDialog`; lists keep filters and page in the URL. Template forms reuse `AgentConfig` validation messages from the API (`AGENT_CONFIG_INVALID` details mapped to fields with `applyServerErrors`).
- **Porting**: Each board is ported with `src/frontend/scripts/ui-port` (see its README and `ui-design/README.md` Section 5), which produces the page stylesheet and a JSX draft. The page is then compared with `previews/<Board>.png` at 1440 px.
- **Alternatives considered**: The older list-page components alone (would not match the approved boards).

## R6. Seed data

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Decision**: No admin seed rows. Opening a report on a seed project would move it to `DISPUTED` and change the seeded demo flow of 005 and 006; the PA3 video creates its report live.
- **Rationale**: The 007 guide marks the seed as optional.
