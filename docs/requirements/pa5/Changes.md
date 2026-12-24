# AgentForge PA5 Changes

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA5-2026

The original comparison covers the PA4 documents at commit `4f13406` (28 November 2026) and the PA5 documents at commit `a19b6ca` (22 December 2026). Section 4 also includes the later AF-79 measurements. The architecture snapshot remains tied to `fe9e26b` on 17 December 2026. The [PA5 test report](../../test/test-report.md) records subsequent application fixes and regression runs.

Section 1 covers the use-case specifications. Sections 2 to 4 cover the API contract and the two architecture documents.

## 1. Use Cases
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The use-case files were checked against the bugs fixed in Sprint 5 (AF-112 to AF-118) and against the PA5 test case designs in `docs/test/test-cases/`. Four files changed; `use-case-model.md` is unchanged and its IDs are now used in every file.

### 1.1 [003 Request Posting](../use-cases/003-requests.md)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Section | Change | Reason |
|---|---|---|
| UC-003-02, A4 | A reply that is not one complete JSON object is sent back to the AI Provider once for repair before the brief is rejected. | The repair step already existed in `LiveChatModel.complete`; BUG-003-02 (AF-117, PR #143) showed that a reply cut off before its last brace was not repaired. |
| UC-003-02, Special Requirements | The brief covers only the AI agent; other software the need asks for, such as a mobile app, a website or a payment system, goes under exclusions. | BUG-003-03 (AF-118, PR #145): TC-003-07 got a brief that promised a mobile app and payments, which are outside the product scope. |
| UC-003-02 A12, UC-003-10 A10 | While the browser is offline, the request fails at once and the screen shows its error. | BUG-003-01 (AF-114, PR #135): mutations used to wait silently for the connection, so TC-003-10 never saw an error or Try again. |

### 1.2 [007 Administration](../use-cases/007-administration.md)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Section | Change | Reason |
|---|---|---|
| UC-007-03 | Removed Manage templates, which duplicated UC-006-10 in `006-agents.md`, with its four prototype images. Added Report violation for the client or builder of the project: reasons, the 20 to 2,000 character description, `REPORT_ALREADY_OPEN`, `PROJECT_INVALID_STATE` and the non-member case, with the UC-005-12 prototypes. | `use-case-model.md` names UC-007-03 Report violation and keeps template management as UC-006-10. The difference was found while designing the 007 test cases (PR #121), which already use the model's IDs. |
| UC-007-04 | Merged Review violation report and Resolve dispute into Resolve report: review, decision note, confirmation, the three outcomes and their messages, the missing-note, release-without-version and already-resolved flows. | The model has one use case, UC-007-04 Resolve report; TC-007-17 to TC-007-21 test the review and the decision as one flow. |
| UC-007-05 | Renumbered Inspect transaction records as View all transactions. | Name and ID of the model. |
| Prototypes | Renamed six images from `uc-007-05-*` and `uc-007-06-*` to `uc-007-04-*` and `uc-007-05-*`, and their figure numbers. | File names follow the new IDs. |
| Scope, Actors and Rules, Traceability | Added reporting by project members, pointed template management to UC-006-10, and replaced the planned `TC-007-001` to `TC-007-016` IDs with the written `TC-007-01` to `TC-007-25`. | The old Traceability table had a TODO for test cases that now exist. |

The numbering note in [docs/test/test-cases/007-admin.md](../../test/test-cases/007-admin.md) no longer has its TODO, because both documents use the same IDs.

### 1.3 [004 Wallet](../use-cases/004-wallet.md) and [005 Proposals](../use-cases/005-proposals.md)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Section | Change | Reason |
|---|---|---|
| UC-004-06, UC-004-07, UC-005-13, Prototype | "Runs inside UC-007-05" now reads UC-007-04. | Release, refund and dismiss are in UC-007-04 Resolve report. |
| UC-004-10, Prototype | "Runs inside UC-007-06" now reads UC-007-05. | The transaction list is UC-007-05. |

The other Sprint 5 fixes did not change a use case. AF-112 fixed the width of the project tabs on a phone, AF-113 made each request commit before its response (which also fixed AF-115), and AF-116 made the registration form require the 2 characters that UC-002-01 already states.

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
| Header | Changed the assignment to PA5-2026 and identified the architecture snapshot as 17 December 2026 at `fe9e26b`. | The snapshot identifies the version underlying the diagrams. The test report provides the record of later fixes. |
| 6, Deployment | Added that the final demo runs on the development setup with `AI_MODE=live`, while the EC2 deployment keeps `AI_MODE=fake`. | The deployment section must match how the demo actually runs. |

Every version in the Section 1 table was checked against `uv.lock` and `package-lock.json`, and every module and component in Sections 3 to 5 against `src/backend/app/modules/` and `src/frontend/src/modules/`; no other difference was found.

## 4. [Architecture](../../analysis-and-design/architecture.md)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Section | Change | Reason |
|---|---|---|
| 5.3, cost of one hosted answer | Documented the provider token counts stored in `visitor_messages` and the AF-79 measurements from 25 live hosted answers on 24 December 2026. | The measured sample gives token usage, platform processing time, and estimated provider cost for the demo café agent. The architecture document retains its broader cost estimates for agents with larger inputs. |
