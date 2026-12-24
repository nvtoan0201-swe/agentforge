# AgentForge PA5 Test Report

Snapshot: `068012809ac8c293bcdfe7836872545c3b12cf39` (`main`, 23 December 2026). This provisional report brings together the execution and defect tables, automated regression results, and local verification of the 101 cases with blank Final statuses. The defect inventory covers six case-file records, one additional documented Sprint 5 fix, two Jira findings from Final-run review, and one defect from the 23 December supplemental checks. Linked Jira statuses were checked on 24 December.

## 1. Test Summary
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Counts are taken from the execution tables, once per case. A blank status is **not recorded**, not a pass. Wallet is included in 005 and approval in 008; neither is counted twice. Run 1 and Final include executions on different dates and commits; see each linked file for details.

| Group | Cases | Run 1 pass | Run 1 fail | Run 1 not recorded | Final pass | Final fail | Final not recorded | Bugs in case files |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [002 Accounts](test-cases/002-accounts.md) | 21 | 0 | 0 | 21 | 0 | 0 | 21 | 0 |
| [003 Requests](test-cases/003-requests.md) | 18 | 15 | 3 | 0 | 18 | 0 | 0 | 3 |
| [005 Proposals and wallet](test-cases/005-proposals.md) | 19 | 18 | 1 | 0 | 19 | 0 | 0 | 1 |
| [006 Agent configuration](test-cases/006-agents.md) | 20 | 20 | 0 | 0 | 0 | 0 | 20 | 1 |
| [007 Administration](test-cases/007-admin.md) | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0 |
| [008 Test chat](test-cases/008-testchat.md) | 17 | 17 | 0 | 0 | 17 | 0 | 0 | 0 |
| [008 Approval](test-cases/008-testchat.md) | 17 | 16 | 1 | 0 | 0 | 0 | 17 | 1 |
| [009 Delivery](test-cases/009-delivery.md) | 18 | 0 | 0 | 18 | 0 | 0 | 18 | 0 |
| **Total** | **155** | **86** | **5** | **64** | **54** | **0** | **101** | **6** |

The 003 and 008 live-AI runs occurred on 21 and 22 December, later than planned, and used the recorded provider. For 003, some Run 1 cases used an unmerged fix in the working tree. The 005 Run 1 was a replay on an earlier revision; consult its case file for the exact conditions. These differences limit comparisons between runs.

### Missing outcomes in the team case files
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

The ranges below identify all 64 blank Run 1 outcomes and all 101 blank Final outcomes in the team case files. Section 6 records the separate local checks for the 101 Final gaps. The case owners still need to record or confirm the applicable results. The original totals are based on the case files at the report snapshot. Recalculate them from the updated case files after M1 and M3 enter their outcomes.

| Group | Run 1 cases with no recorded outcome | Final cases with no recorded outcome |
|---|---|---|
| [002 Accounts](test-cases/002-accounts.md) | TC-002-01 to TC-002-21 | TC-002-01 to TC-002-21 |
| [006 Agent configuration](test-cases/006-agents.md) | None | TC-006-01 to TC-006-20 |
| [007 Administration](test-cases/007-admin.md) | TC-007-01 to TC-007-25 | TC-007-01 to TC-007-25 |
| [008 Approval](test-cases/008-testchat.md) | None | TC-008-30 to TC-008-46 |
| [009 Delivery](test-cases/009-delivery.md) | TC-009-01 to TC-009-18 | TC-009-01 to TC-009-18 |

### Automated regression
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Suite | Command | Revision | Result |
|---|---|---|---|
| Frontend | `npm test -- --maxWorkers=2 --testTimeout=15000` | `0680128` | 149 passed, 0 failed (31 files); 23 December 2026 |
| Backend (full Windows run) | `pytest -q` | `0680128` | 774 passed, 1 environment failure (Python 3.10 package test) |
| Backend (Windows repeat by module) | pytest in 8 application module suites | `0680128` | 614 passed, 1 packaging test deselected on Windows and run on Linux |
| Python 3.10 packaging (Linux) | `pytest -q tests/modules/delivery/test_package.py::test_the_package_installs_and_answers_on_python_3_10` | `0680128` | 1 passed using an isolated PostgreSQL database and an in-test fake provider |

The backend failure was `test_the_package_installs_and_answers_on_python_3_10`: the first run could not find `uv` on PATH. A separate retry with `uv` on PATH still failed because Python 3.10 was unavailable locally and its download failed DNS resolution. A separate Linux container completed the same test successfully, including package installation on Python 3.10 and an expected answer. Across Windows and Linux, all 775 backend tests passed on this revision.

The team guide schedules the freeze for 17 December 2026 at 18:00 ICT. The last first-parent main commit before that time is 05accab825d5e32521b8b3be2ce54b3af26daac4 (15:32 ICT). This report uses that commit as the best available freeze baseline. The architecture document identifies fe9e26b as its earlier snapshot on the same day. No official freeze tag or contemporaneous run log was found. The first replay was performed on 23 December, followed by a backend repeat from VS Code. [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132) reports 772 backend tests passed for its fix, without establishing it as the required freeze run.

### Code freeze replay
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Suite | Revision | Result |
|---|---|---|
| Frontend | `05accab` | 145 passed, 0 failed across 30 files |
| Backend | `05accab` | 772 passed, 0 failed, including the Python 3.10 package test |
| Backend repeat from VS Code | `05accab` | 772 passed, 0 failed in 274.91 s (4 min 35 s), confirmed by the contributor’s Terminal screenshot |

Codex ran the automated freeze-baseline replay on 23 December for AF-102. Bế Trọng Cường (M5) ran the subsequent backend repeat from VS Code. The frontend total of 145 is from the completed Codex replay.

The frontend ran `npm test -- --maxWorkers=2 --testTimeout=15000`. For the backend, Codex created the local `af102_worker_setup.py` pytest plugin for the AF-102 replay. The `af102-freeze-xdist.py` Docker runner mounted the plugin read-only at `/pymod/af102_worker_setup.py` and set `PYTHONPATH=/pymod`. It used Python 3.12 on Linux and ran `uv run --locked --with pytest-xdist pytest -q -p af102_worker_setup -n 4 --dist loadscope`. The hook appended the xdist worker name to the test database name, so the four workers used separate PostgreSQL databases. Both backend runs included the Python 3.10 packaging test. The plugin lived in the local AF-102 working files outside the AgentForge checkout.

![VS Code Terminal showing 772 backend tests passed in 274.91 seconds](evidence/af-102/05accab-backend-vscode-terminal.png)

*Figure 1. M5’s backend freeze-baseline repeat on `05accab`. VS Code Terminal recorded 772 tests passed in 274.91 seconds.*

## 2. Bug Report
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Recorded case-file severities and statuses are identified below. Separate local retests are dated. The defect register also includes a Sprint 5 fix, two findings from the review of the Final runs, and a finding from the supplemental regression.

### BUG-002-01 — Registration submits a one-character display name
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-116](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-116), fixed by [PR #141](https://github.com/nvtoan0201-swe/agentforge/pull/141). The PR identifies this defect from the AF-94 test review. The case-file bug table omits it. The PR supplies no severity. Suggested severity is Medium for form validation. Related coverage is [TC-002-01](test-cases/002-accounts.md), with a separate boundary replay below.

On Register, enter a one-character display name and valid values for the other fields, then submit. The expected result is an inline two-character minimum message and zero registration requests. On `05accab`, Chrome sent one registration request and received 400 VALIDATION_FAILED. On `0680128`, the inline message appeared and Chrome sent zero registration requests. This replay locally verifies the fix. Original Run 1 and Final case-file counts are unchanged.

### BUG-003-01 — Offline drafting hangs
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-114](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-114); Medium; case-file status **Verified**; [TC-003-10](test-cases/003-requests.md); fix [PR #135](https://github.com/nvtoan0201-swe/agentforge/pull/135). Answer the first questions, go offline, and submit the last answer. Expected: an error and retry option while retaining answers. Run 1: drafting remained in progress for 90 seconds without an error or retry, then resumed automatically after reconnection. Final: error and retry appeared in under a second; retry succeeded.

### BUG-003-02 — Incomplete JSON prevents brief generation
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-117](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-117); High; case-file status **Verified**; [TC-003-02](test-cases/003-requests.md); fix [PR #143](https://github.com/nvtoan0201-swe/agentforge/pull/143). Submit a need and answer the live AI questions. Expected: a complete brief in a draft. Run 1: the provider response omitted the final brace; the application selected the inner object, returned 502 and showed an error instead of repairing it. Final: a complete brief was recorded. The model response is nondeterministic; see the [Run 1 evidence](evidence/003-requests/tc-002-run1.md).

### BUG-003-03 — Brief promises out-of-scope work
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-118](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-118); Medium; case-file status **Verified**; [TC-003-07](test-cases/003-requests.md); fix [PR #145](https://github.com/nvtoan0201-swe/agentforge/pull/145). Ask for a shopping app, payments and a size chatbot, then answer the questions. Expected: the brief scopes the chatbot and excludes the app and payment system. Run 1: it promised the app and checkout and requested payment API credentials. Final: the app and payments were placed out of scope; see [evidence](evidence/003-requests/tc-007-final.md).

### BUG-005-01 — Cancellation response precedes visible refund
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-115](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-115); Medium; case-file status **Verified**; [TC-005-16](test-cases/005-proposals.md); fix [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132), filed under AF-113. Cancel a project with held escrow and immediately read escrow on a separate connection. Expected: the first read shows REFUNDED and the full amount is returned once without a fee. Run 1 replay: the first read showed HELD and the next read after 100 ms showed REFUNDED; the ledger balanced. Final: the first read showed REFUNDED.

### BUG-006-01 — Intermittent save-to-library 404
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Case file lists [AF-113](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-113); Medium; case-file status **Open**; [TC-006-09](test-cases/006-agents.md). With a ready document, create a skill, attach the document and save it to the library. Expected: a success message and the skill with one document in the library. Actual: one earlier attempt returned 404; ten subsequent attempts did not reproduce it and the recorded Run 1 is Pass. [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132) identifies this bug, attributes it to the response preceding the database commit, and reports a controlled reproduction (40/40 before and 40/40 successful after the fix). The case file still says Open. A 23 December Chrome retest received 201 and displayed the saved skill with its document. Jira shows **Done**. Reconcile the original case file with the supplemental result.

### BUG-008-20 — Project tabs overflow on mobile
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-112](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-112); Medium; case-file status **Open**; [TC-008-42](test-cases/008-testchat.md); related fix [PR #131](https://github.com/nvtoan0201-swe/agentforge/pull/131) merged. On a 390 × 844 viewport open test chat, open the approval dialog and choose Keep testing. Expected: the page and controls fit without horizontal scrolling. Run 1: the controls fit but the project tabs extended to 437 px, causing 47 px overflow; [screenshot](evidence/008-testchat/tc-042-run1-mobile-overflow.png). The 23 December Chrome retest at 390 × 844 passed. Jira shows **Done**. Update the original case file after the owner confirms the retest.

### BUG-009-01 — Public chat starts an account refresh
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-121](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-121), Jira status **To Do** and priority **Medium**. Found on 23 December 2026 on `0680128` while checking [TC-009-12](test-cases/009-delivery.md) in Chrome with a seeded client session.

In a Chrome window signed in as the seeded client, open the public assistant link in a new tab and send a question. The case expects public chat to omit account credentials and page startup to send no account refresh request. The three recorded public chat API requests omitted both `Authorization` and `Cookie`. Page startup issued a separate `POST /api/v1/auth/refresh` that returned 200. The case failed its no-refresh assertion. The recorded observation lists header presence and response status. See the [supplemental observation](#per-case-observations).

### BUG-003-04 — Save draft shows the raw deadline validation error
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119), Jira status **To Do** and priority **Low**. [TC-003-14](test-cases/003-requests.md). Enter today’s date as the deadline and select Save draft. The expected behavior is the same inline date check used by Publish. The Final run recorded that the invalid date was rejected and the server’s raw validation message appeared. Jira records the message handling as a defect found during review.

### BUG-008-01 — Test chat offers an example booking number
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

[AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119), Jira status **To Do** and priority **Low**. [TC-008-04](test-cases/008-testchat.md). In a live test chat for the booking-status skill, ask about a booking without supplying a number. The agent should ask for the missing number. Jira records a response that also suggested the example value from the action description.

## 3. Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Recorded failed case | Run 1 | Final | Bug |
|---|---|---|---|
| TC-003-02 | Fail | Pass | BUG-003-02 |
| TC-003-07 | Fail | Pass | BUG-003-03 |
| TC-003-10 | Fail | Pass | BUG-003-01 |
| TC-005-16 | Fail | Pass | BUG-005-01 |
| TC-008-42 | Fail | Not recorded | BUG-008-20 |

Every Fail in the original execution tables has a bug ID and each of the six entries in their bug tables links to a case. BUG-006-01 links to TC-006-09 because of its intermittent observation. The supplementary registration boundary replay maps to BUG-002-01. The table below traces the 23 December supplemental failure and the two defects identified during review of the Final runs.

| Case | Recorded Run 1 | Recorded Final | Evidence | Defect | Jira |
|---|---|---|---|---|---|
| [TC-009-12](test-cases/009-delivery.md) | Not recorded | Not recorded | Failed the account refresh assertion in the 23 December supplemental run | [BUG-009-01](#bug-009-01--public-chat-starts-an-account-refresh) | [AF-121](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-121) |
| [TC-003-14](test-cases/003-requests.md) | Pass | Pass | Final-run review identified the raw deadline validation message | [BUG-003-04](#bug-003-04--save-draft-shows-the-raw-deadline-validation-error) | [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119) |
| [TC-008-04](test-cases/008-testchat.md) | Pass | Pass | Final-run review identified a response suggesting an example booking number | [BUG-008-01](#bug-008-01--test-chat-offers-an-example-booking-number) | [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119) |

## 4. Open Issues and Known Limitations
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- The original execution tables lack 64 Run 1 and 101 Final statuses. Section 6 supplies dated supplemental observations for the 101 Final gaps. Confirm which alternate checks the team accepts, finish the partial checks, and record the validated outcomes in the case files.
- BUG-006-01 passed the supplemental Chrome retest. Reconcile the Open case-file status with the merged PR #132 and this result. TC-008-42 passed the supplemental 390 px retest after PR #131. Jira lists both defects as **Done**. The original case files still require reconciliation.
- Track the supplemental Delivery defect in [AF-121](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-121) and the two Final-run review defects in [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119). Both Jira tasks were **To Do** on 24 December.
- Confirm the freeze baseline with the team if there is a separate tag or log. This report ran both automated suites on the last main commit before the scheduled freeze. Original freeze-day logs were not available.
- The archived runner records for the 23 December supplemental checks are linked in Section 6. Figure 1 documents the backend freeze-baseline repeat.
- The supplemental run used the fake AI provider and newly seeded data. The repository preserves the two earlier live Requests and Test Chat runs. The independent package test now passes on Linux with a fake provider. Live Delivery checks and a live standalone answer need provider configuration.

## 5. Conclusion
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Decision for review: the execution exit criterion remains unmet.** The original case files lack 64 Run 1 and 101 Final statuses. The supplemental checks cover all 101 Final gaps, with 62 Pass, 38 Partial and one Fail. All five original failures link to bugs. The freeze-baseline replay passed 145 frontend and 772 backend tests. The supplemental failure links to [AF-121](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-121). The linked Jira defects in this report include no open Critical or High defect as of 24 December.

| Handoff | Evidence still needed |
|---|---|
| M3, Accounts / Administration / Delivery | Complete the 64 missing Run 1 records or identify their archived results. Review the supplemental checks and finish the remaining UI and live Delivery assertions. |
| M1, Agent Configuration / Approval | Review the supplemental observations and reconcile the two previously Open case-file entries for save-to-library and mobile approval. Record whichever Final results the case owners accept. |
| M5, report and defect tracking | Track [AF-121](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-121) and [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119) and publish the report for M1 review. |

The data in this report preserves the original dates and clearly identifies replay and supplemental evidence.

## 6. Supplemental Regression on 23 December 2026
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

Codex ran these supplemental checks on 23 December for Bế Trọng Cường (M5, AF-102). Revision `0680128`. Local Chrome with isolated PostgreSQL databases and seeded demo accounts. Browser steps ran through Playwright. Some checks used the real API, a separate fixture, or existing automated tests. Pass means the scenario described in the observation passed. Partial means that at least one documented step, fixture, or UI assertion remains. The pre-existing Final results for 003 Requests, 005 Proposals and 008 Test Chat cover 54 cases. The source tree under `src/` matches the 003 and 008 Final revision `04a3934`. The four proposals and wallet application module directories also match the 005 Final revision `ec02ac0`. This supplemental run focused on the other 101 cases. Section 1 preserves the original Run 1 and Final records.

| Group | Checked | Pass | Partial | Fail |
|---|---:|---:|---:|---:|
| 002 Accounts | 21 | 20 | 1 | 0 |
| 006 Agent configuration | 20 | 4 | 16 | 0 |
| 007 Administration | 25 | 9 | 16 | 0 |
| 008 Approval | 17 | 17 | 0 | 0 |
| 009 Delivery | 18 | 12 | 5 | 1 |
| **Total** | **101** | **62** | **38** | **1** |

The [sanitized runner log](evidence/af-102/2026-12-23-supplemental-regression.jsonl) collects 156 records from the four JSONL files saved during the 23 December checks. The log retains the source filename, line number, case ID, and recorded outcome for each attempt. For each case, the record marked as `true` in `counted_in_report` supports the outcome below. The export keeps retry outcomes and omits raw diagnostics and potentially sensitive observations. The source records contain case-level outcomes, with the date and revision documented above.

### Supplemental Chrome screenshots
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

These Chrome captures are from selected checks on 23 December 2026. The runner log above records all 101 case outcomes.

![Forgot password page with the centered reset form](evidence/af-102/2026-12-23-tc-002-21-forgot-password.png)

*Figure 2. TC-002-21 (Partial). Chrome capture showing the centered password-reset form during the Accounts visual check.*

![Approval dialog with both buttons visible at 390 pixels](evidence/af-102/2026-12-23-tc-008-42-approval-mobile.png)

*Figure 3. TC-008-42 (Pass). Chrome capture of the mobile approval dialog at 390 px. Both controls are visible. The dialog uses seeded demo data.*

![Public chat at 390 pixels showing a grounded answer and the composer](evidence/af-102/2026-12-23-tc-009-17-public-chat-mobile.png)

*Figure 4. TC-009-17 (Pass). Chrome capture of public chat at 390 px, showing the reply, its source, and the message composer.*

### Per-case observations
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Case | Result | Observation |
|---|---|---|
| TC-002-01 | Pass | Registration 201; client sidebar and QC; wallet $0.00; no token keys in web storage. |
| TC-002-02 | Pass | Builder 201, profile submitted, Pending, Find work hidden and direct requests page restricted. |
| TC-002-03 | Pass | 409 AUTH_EMAIL_TAKEN for case-variant address; form error shown; no session. |
| TC-002-04 | Pass | All three inputs showed their specified inline validation messages; zero register POSTs. |
| TC-002-05 | Pass | All three inputs showed their specified inline validation messages; zero register POSTs. |
| TC-002-06 | Pass | 400 VALIDATION_FAILED with role field; no successful registration. |
| TC-002-07 | Pass | Client workspace, HttpOnly SameSite=Strict refresh cookie and no web storage token. |
| TC-002-08 | Pass | Both requests returned 401 with identical code, message and empty details. |
| TC-002-09 | Pass | Admin blocked synthetic account in UI; browser sign-in returned 403 USER_BLOCKED and issued no cookie. |
| TC-002-10 | Pass | Five wrong attempts and subsequent correct password all got generic 401, with no session. |
| TC-002-11 | Pass | Refresh 200 after reload; cookie rotated and wallet still displayed $3,500.00. |
| TC-002-12 | Pass | Logout 204 and cookie removed; Back and direct wallet access return to sign-in. |
| TC-002-13 | Pass | Direct signed-out wallet redirected to sign-in and login returned to wallet. |
| TC-002-14 | Pass | Known and unknown email both produced 204 and same 30-minute confirmation. |
| TC-002-15 | Pass | Missing-token screen showed recovery link and reached forgot password. |
| TC-002-16 | Pass | Mismatch rejected locally; invalid token produced 400 and recovery guidance. |
| TC-002-17 | Pass | Display name saved, persisted across reload, and restored. |
| TC-002-18 | Pass | Incorrect current password returned 401 and field error; original password still works. |
| TC-002-19 | Pass | Approved builder shown to client, pending profile hidden from client, owner sees profile and Pending. |
| TC-002-20 | Pass | At 390 x 844, controls and errors visible and page width does not overflow. |
| TC-002-21 | Partial | Compared four Chrome screenshots with Auth, Forgot and Account boards. Split auth hero, centered reset form and Profile/Password columns were present. Account omissions are documented. Exact visual parity was not signed off. |
| TC-006-01 | Partial | Fresh seeded editor loaded FAQ Assistant through API, template ID and instructions persisted. |
| TC-006-02 | Partial | Invalid configuration was rejected via API and the prior draft remained intact. |
| TC-006-03 | Pass | Uploaded clinic-prices.txt and verified that ingestion reached READY. |
| TC-006-04 | Partial | Live API refused unsupported .exe (415 UNSUPPORTED_FILE_TYPE); no new document was stored. |
| TC-006-05 | Partial | Invalid configuration was rejected via API and the prior draft remained intact. |
| TC-006-06 | Partial | A synthetic HTTPS loopback URL persisted in the test draft. The automated fake-mode action test passed and asserted no outbound call. Original private-host URL matrix was not sent or replayed. |
| TC-006-07 | Pass | Chrome reported invalid mock JSON and sent no draft save request. |
| TC-006-08 | Partial | Invalid configuration was rejected via API and the prior draft remained intact. |
| TC-006-09 | Pass | Chrome created a new skill with a ready document, immediately saved it with HTTP 201, showed the success toast and listed one attached document in Skill library. Earlier 404 did not recur. |
| TC-006-10 | Partial | Imported library skill into a separate draft and verified a distinct READY document copy via live API. |
| TC-006-11 | Partial | Second save under same default name returned 409 via live API. |
| TC-006-12 | Partial | Builder confirmed the first version in Chrome and backend persisted version 1. Client chat follow-up checked separately. |
| TC-006-13 | Partial | Client fetched both read-only version snapshots. V1 retained original configuration and changes status; V2 included only the intended instruction edit and was submitted. Used instruction change instead of rename. |
| TC-006-14 | Partial | No-instructions draft did not submit and created no version, verified via API. |
| TC-006-15 | Partial | With document held in PROCESSING on the test DB, Chrome displayed Fix this to continue, did not open confirmation, and added no version. |
| TC-006-16 | Partial | Blank TXT became FAILED and submit returned 409 AGENT_DOCUMENT_NOT_READY for the real fixture. |
| TC-006-17 | Partial | Repeated submit refused and version count stayed at one. API. |
| TC-006-18 | Partial | Project client did not receive builder draft and was refused draft updates via API. |
| TC-006-19 | Pass | Unauthorized project fixture remained unavailable in Chrome and API returned 404. |
| TC-006-20 | Partial | Mobile editor and submit control fit the viewport. Submit interaction separately covered by approval suite. |
| TC-007-01 | Partial | Chrome admin cancelled then confirmed approval for Chi Vo; approved builder successfully sent the $1,000 proposal through API. |
| TC-007-02 | Partial | Synthetic builder registered, submitted profile and admin rejected it through API. |
| TC-007-03 | Partial | Rejected builder could not send a proposal (403); sidebar restriction remains to verify for this user. |
| TC-007-04 | Partial | Editing a rejected builder profile returned it to Pending via API. |
| TC-007-05 | Pass | Approved builder had no reject button, and API returned 409 CONFLICT. |
| TC-007-06 | Pass | Chrome showed You for own admin account, matched client2, restored URL filters after reload, showed empty results and cleared the filters. |
| TC-007-07 | Pass | Block signed out the active client, valid credentials returned 403, project stayed in progress, unblock restored login. |
| TC-007-08 | Partial | Admin created and edited a template; builder loaded it in a selected project and the sample answer persisted. Executed using live API. |
| TC-007-09 | Pass | Duplicate template gave 409 and marked the template name field invalid. Cancelling left the catalog unchanged. |
| TC-007-10 | Partial | API confirmed template visibility and retained loaded draft content. |
| TC-007-11 | Partial | API confirmed reactivated template visible to builder. |
| TC-007-12 | Pass | Chrome refused empty reason and invalid description lengths of 19 and 2,001 with inline validation. No report POST was sent. |
| TC-007-13 | Pass | Report returned 201; project moved to DISPUTED and Cancel project was absent in Chrome. |
| TC-007-14 | Partial | Duplicate report refused and only one open report exists, verified over API. |
| TC-007-15 | Pass | Chrome withheld report form and live API returned 404 for outside client. |
| TC-007-16 | Pass | Approved project report was refused with 409 PROJECT_INVALID_STATE, browser displayed the error, and admin list was unchanged. |
| TC-007-17 | Partial | Missing note returned 400 and Release without version returned 409. Funds and state remained unchanged. |
| TC-007-18 | Partial | Dismiss resolved report, returned project to IN_PROGRESS and moved no funds. API. |
| TC-007-19 | Partial | Refund moved the entire $1,500 to client, held balance became zero, builder balance unchanged and project CANCELLED. API. |
| TC-007-20 | Partial | The $1,000 submitted project approved with $900 builder payout and $100 platform fee in ledger. API. |
| TC-007-21 | Partial | Second resolution returned 409 and there was no additional ledger movement. |
| TC-007-22 | Partial | Admin API filters, credits and platform rows confirmed; URL reload interactions not checked. |
| TC-007-23 | Pass | Both seeded non-admin roles were blocked on five Chrome admin routes, four admin API reads and the three admin mutations. Sandbox fixtures were unchanged. |
| TC-007-24 | Partial | Chrome pages fit 390 px and screenshots saved; navigation interaction remains. |
| TC-007-25 | Partial | Compared six 1440 px screenshots with the boards. Sidebar order, header, badges, tables, template switches and two report cards were present. Current tables add filters and the report form omits the board screenshot field. Exact visual parity needs owner review. |
| TC-008-30 | Pass | Approval without a submitted version returned 409; wallet retained $3,500 available and $1,500 held. |
| TC-008-31 | Pass | Builder sees notes without decision controls; API returned 403 and project stayed Ready for review. |
| TC-008-32 | Pass | Approval dialog closes without approval; $1,500 still held. |
| TC-008-33 | Pass | Empty feedback remained in dialog and 2 of 2 requests remained. |
| TC-008-34 | Pass | 2,001-character feedback returned 400; revision count and notes unchanged. |
| TC-008-35 | Pass | Client sent feedback and used one revision; note and project state updated; builder version 1 visible. |
| TC-008-36 | Pass | Duplicate request returned 409 with project notes and revision count unchanged. |
| TC-008-37 | Pass | Versions 2 and 3 submitted; both revisions consumed; API returned 409 REVISION_LIMIT_REACHED. |
| TC-008-38 | Pass | Client and builder notes appeared by author in insertion order and had no edit/delete controls. |
| TC-008-39 | Pass | Whitespace note refused and notes unchanged. |
| TC-008-40 | Pass | Admin sees existing notes and read-only UI; adding a note returned 403. |
| TC-008-41 | Pass | Outside client sees project not found; notes returned 404. |
| TC-008-42 | Pass | 390px viewport with 390px scrollWidth, both payment dialog buttons inside viewport, close worked. |
| TC-008-43 | Pass | Version 3 approval showed the 90/10 split, redirected to Delivery and offered website sharing. |
| TC-008-44 | Pass | Wallet and real admin ledger confirmed $3,500 client available, $0 held, $1,350 builder and $150 fee into $300 platform balance. |
| TC-008-45 | Pass | All project chat sessions closed; browser showed read-only and no decision or chat input. |
| TC-008-46 | Pass | Repeated approval returned 409 and ledger still contained exactly one release and one platform fee. |
| TC-009-01 | Pass | Anonymous Chrome chat grounded its opening-hours answer in bakery FAQ and restored it on reload. Fake mode. |
| TC-009-02 | Pass | Widget opened embedded chat, answered with $35 and FAQ source, and removed iframe when closed. Fake mode. |
| TC-009-03 | Pass | Real browser answer debited exactly 5 cents, created USAGE_CHARGE and incremented all three deployment counters. |
| TC-009-04 | Partial | With fixture wallet set to zero, visitor saw only neutral unavailability, Send disabled, no charge. Did not verify owner banner in Chrome. |
| TC-009-05 | Pass | Pause disabled the public assistant without charging the wallet; Resume restored grounded chat. |
| TC-009-06 | Partial | Fresh cap of 1: first answer charged 5 cents, second returned 409, owner saw DAILY_LIMIT in API and visitor saw unavailability. |
| TC-009-07 | Pass | Cancel kept the key; replace changed the widget key, old page returned not found and new link answered. |
| TC-009-08 | Pass | Verified three usage cards, exact clipboard values, handoff-only filter, and Visitor/Agent transcript on Chrome. |
| TC-009-09 | Pass | Complaint triggered a stored handed-off conversation visible through the owner filter. |
| TC-009-10 | Pass | Saved origin allowlist in Chrome. Local widget displayed website restriction and disabled composer. Direct public link still answered from bakery FAQ; settings restored. |
| TC-009-11 | Pass | All three invalid settings showed field errors, no success toast appeared, and the original settings survived reload. |
| TC-009-12 | Fail | [BUG-009-01](#bug-009-01--public-chat-starts-an-account-refresh). Chrome capped input at 2,000 and prevented blank submission. Checked 3 public API requests: none had Authorization or Cookie. Loading the public page still caused 1 separate POST /auth/refresh request(s), status [200], contrary to the case. |
| TC-009-13 | Partial | Downloaded the ZIP and checked runner and names-only env sample. The package install and answer test passed with Python 3.10 on Linux using a local fake provider. A live-provider standalone run remains unverified. |
| TC-009-14 | Partial | Live API stored both reviews and rejected duplicate; UI and exact public rating display remain to verify. |
| TC-009-15 | Pass | Builder saw review panel only and non-member received Delivery not found plus API 404. |
| TC-009-16 | Pass | Fresh seeded unapproved dental project showed Delivery not found and approval guidance. |
| TC-009-17 | Pass | Grounded public chat and composer fit 390px with no page overflow. |
| TC-009-18 | Partial | Compared Delivery and public chat at 1440 px. Delivery followed documented R11 card and settings changes. The PublicChat board depicts an embedded bakery page, while this case opens the standalone link. Exact visual parity needs clarification. |
