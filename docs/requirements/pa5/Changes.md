# AgentForge PA5 Changes

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA5-2026

This report compares the PA4 documents at commit `4f13406` (28 November 2026) with their final versions on `main`. TODO: record the final `main` commit after AF-105 and AF-106 are merged. The application source code did not change between the PA4 snapshot and code freeze on 17 December 2026, so the architecture and design changes are corrections and clarifications found while checking the documents against the code for the final submission.

Section 1 covers the use-case specifications. Sections 2 to 4 cover the API contract and the two architecture documents.

## 1. Use Cases
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- M4 (AF-105): one table per changed use-case file, with the columns Section, Change and Reason, as in docs/requirements/pa4/Changes.md. Include the UC-007 numbering difference between 007-administration.md and use-case-model.md reported in PR #121. -->

## 2. [API Contract](../../analysis-and-design/api/openapi.yaml)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Section | Change | Reason |
|---|---|---|
| `POST /api/v1/admin/reports/{reportId}/resolve` | Added `PROJECT_INVALID_STATE` to the listed errors, with the two cases that return it: Release before a version was submitted, and Dismiss from a status that cannot be restored. Regenerated `src/frontend/src/shared/api/schema.d.ts`, whose only change is this description. | The service already returns this error and `test_release_without_a_submitted_version_changes_nothing` asserts it; the gap was found while reviewing the 007 test cases (PR #121). |

The 79 operations of the contract were compared with the routes that FastAPI serves on `main`; no operation was missing on either side.

## 3. [Software Architecture](../../analysis-and-design/software-architecture.md)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Section | Change | Reason |
|---|---|---|
| Header | Changed the assignment to PA5-2026 and the snapshot to 17 December 2026 at `fe9e26b`, stating that the source code is unchanged since the PA4 snapshot. | The document is the final architecture of the product. |
| 6, Deployment | Added that the final demo runs on the development setup with `AI_MODE=live`, while the EC2 deployment keeps `AI_MODE=fake`. | The deployment section must match how the demo actually runs. |

Every version in the Section 1 table was checked against `uv.lock` and `package-lock.json`, and every module and component in Sections 3 to 5 against `src/backend/app/modules/` and `src/frontend/src/modules/`; no other difference was found.

## 4. [Architecture](../../analysis-and-design/architecture.md)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Section | Change | Reason |
|---|---|---|
| 5.3, cost of one hosted answer | Stated that hosted answers already store `prompt_tokens` and `completion_tokens` in `visitor_messages`, and narrowed the AF-79 TODO to the remaining measurement of 20 to 30 live answers. | The token recording was implemented in feature 009; only the measurement is still open. |
