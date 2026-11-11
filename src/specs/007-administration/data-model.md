# Data Model: Marketplace Administration (007)

**Source of truth**: `docs/analysis-and-design/data-model.md` Section 3.7 and `state-machines.md` Sections 4 and 8. This file only restates what feature 007 needs.

## Table Owned by `admin`: `violation_reports`

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

Created by the migration `admin: create violation_reports`, after the latest head on `main`.

| Column | Type | Req. | Rule |
|---|---|---|---|
| `id` | uuid | yes | PK, UUID v4 from the application |
| `project_id` | uuid | yes | FK `projects.id`; indexed |
| `reporter_id` | uuid | yes | FK `users.id`; the client or builder who reported |
| `reason` | text | yes | `CHECK` in `NON_DELIVERY`, `POOR_QUALITY`, `ABUSE`, `OTHER` |
| `description` | text | yes | 20–2,000 characters (validated by the request schema; `CHECK` on length) |
| `status` | text | yes | `CHECK` in `OPEN`, `RESOLVED`; starts `OPEN` |
| `resolution` | text | no | `CHECK` in `RELEASE`, `REFUND`, `DISMISS`; set when resolved |
| `resolution_note` | text | no | 1–2,000 characters; set when resolved |
| `resolved_by` | uuid | no | FK `users.id`; the administrator |
| `resolved_at` | timestamptz | no | Set when resolved |
| `created_at`, `updated_at` | timestamptz | yes | Standard timestamps |

Constraints and indexes:

- Partial unique index on `(project_id)` where `status = 'OPEN'`: at most one open report per project, also under concurrent requests.
- Index on `(status, created_at)` for the admin list (open first, then newest).
- `CHECK ((status = 'OPEN' AND resolution IS NULL AND resolution_note IS NULL AND resolved_by IS NULL AND resolved_at IS NULL) OR (status = 'RESOLVED' AND resolution IS NOT NULL AND resolution_note IS NOT NULL AND resolved_by IS NOT NULL AND resolved_at IS NOT NULL))`.
- Foreign keys to `projects` and `users` are allowed because both tables exist on `main` (features 002 and 005 are merged).

## State Transitions

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```mermaid
stateDiagram-v2
    [*] --> OPEN: member reports (project becomes DISPUTED)
    OPEN --> RESOLVED: admin decides RELEASE, REFUND or DISMISS
    RESOLVED --> [*]
```

*Figure 1: Violation report lifecycle. A resolved report never changes again.*

| Report change | Project change (by `proposals`) | Money (by `wallet`) |
|---|---|---|
| — → `OPEN` | `IN_PROGRESS`, `SUBMITTED` or `REVISION_REQUESTED` → `DISPUTED`; previous status saved | none |
| `OPEN` → `RESOLVED` (`RELEASE`) | `DISPUTED` → `APPROVED`; only if the previous status was `SUBMITTED` or `REVISION_REQUESTED` | escrow released: builder amount − fee, platform fee |
| `OPEN` → `RESOLVED` (`REFUND`) | `DISPUTED` → `CANCELLED` | escrow refunded to the client |
| `OPEN` → `RESOLVED` (`DISMISS`) | `DISPUTED` → previous status | none |

## Data Read Through Other Modules

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

`admin` never reads these tables directly. It calls the owner's service (modules.md Sections 5.1, 5.3, 5.6).

| Data | Owner | Called method | Used by |
|---|---|---|---|
| Users (`Me` fields) | `accounts` | `UserService.list_users`, `block_user`, `unblock_user`, `get_me`, `get_users` | users page, report and transaction rows |
| Builder profiles | `accounts` | `BuilderService.list_builder_profiles`*, `get_profile_for_viewer` (with the admin as viewer), `set_approval` | builders page |
| Project summary and title | `proposals` | `ProjectService.require_member`, `get_project`, `get_project_titles`*, `open_dispute`, `resolve_dispute` | report form, reports page |
| Transactions | `wallet` | `WalletService.list_all_transactions` | transactions page |
| Templates | `agents` | `/templates` endpoints, from the frontend only | templates page |

\* Added by the shared setup step (research R1 and R2).
