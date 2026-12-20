# Feature 005 Implementation and Test Report

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 05/11/2026 | Dương Văn Phước | feat: implement proposals and project lifecycle (005) |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |

## Scope and Dependencies
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Feature 005 implements the eight proposal/project endpoints, the five frontend pages, the complete public `ProjectService`, and deterministic demo data. Selecting a builder holds escrow, assigns the request and updates proposals in one transaction. Project transitions lock and refresh the project row; event failures roll back the transition and wallet changes.

Migration `0005` follows `0004`. Its `projects.latest_version_no` counter depends on [design PR #59](https://github.com/nvtoan0201-swe/agentforge/pull/59), which must be reviewed before this implementation is merged. The counter advances in the same transaction as the agent version; no public service signature or endpoint schema changes.

The implementation also corrects the platform-wallet upsert predicate to match its partial unique index under PostgreSQL generic prepared plans. A regression test forces that query-plan mode. Existing agents tests now declare their project dependency double explicitly; new integration tests exercise the real project service. Router/auth test fixtures were updated because the project and proposal pages are no longer placeholders. The seed test supplies its test settings to accounts and uses the deterministic embedder.

## Verification
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Verification uses Python 3.12, PostgreSQL 16 with pgvector in an isolated localhost container, and the locked frontend dependencies. No live AI provider or external payment service is called.

| Check | Result |
|---|---|
| Full backend suite, `pytest -q --tb=short` | 443 tests passed |
| Full frontend suite, `npm test -- --maxWorkers=2` | 77 tests passed |
| Backend, `ruff check app tests`, `ruff format --check app tests`, `mypy app` | Passed; mypy checked 100 source files |
| Frontend, `npm run lint` and `npm run build` | Passed; build reports a bundle-size warning |
| Migration | Upgrade through `0005` succeeded on an initially empty test database |
| Seed | Complete seed ran twice successfully with fake embeddings; project, proposal and escrow counts remained stable |
| UI inspection | Chromium screenshots at 1440 px and 390 px, using explicit mock API fixtures |

The backend tests cover validation and ownership, duplicate proposals, non-published requests, withdrawal, comparison with one bulk builder-card call, project visibility, insufficient funds, failure after escrow hold, simultaneous selection/submission/cancellation, all project lifecycle branches, the revision limit, event rollback, and version-counter consistency with the real agents module.

Cases involving report creation and its partial unique index (TC-005-023 and TC-005-030), project-note insertion, and hosted deployment creation belong to the later admin/testchat/delivery implementations. This report verifies the project-service transitions and events they consume; it does not claim those later workflows are implemented. At the time of this run, the request module's `proposalCount` was still a placeholder. It is now kept by `proposals` through `RequestService.add_proposal` and `remove_proposal` (migration `0006`, TC-005-037).

## UI Evidence
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

These screenshots use synthetic people and mocked API responses for visual verification. Real database behavior is covered by the backend tests.

![Comparison of builder proposals](evidence/005-proposals/01-compare-proposals.png)
*Figure 1: The client compares builder experience, rating, price and delivery time.*

![Escrow confirmation](evidence/005-proposals/02-escrow-confirmation.png)
*Figure 2: Selecting a builder requires confirmation of the exact amount held in escrow.*

![Project overview](evidence/005-proposals/03-project-overview.png)
*Figure 3: The overview displays project status, version and revision information with links to related modules.*

![Mobile project overview](evidence/005-proposals/04-project-mobile.png)
*Figure 4: The project overview at 390 px; navigation tabs scroll horizontally.*
