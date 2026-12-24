# AgentForge PA5 Test Report

The execution and defect tables are based on [`ef876d9bcd4a5e63e1788d71dd5288ec8f66334c`](https://github.com/nvtoan0201-swe/agentforge/commit/ef876d9bcd4a5e63e1788d71dd5288ec8f66334c) (`main`, 24 December 2026). The report covers nine defects in the case files, including two findings from the review of Final runs, and one issue fixed before Run 1. Regression runs are listed under their own revisions. Jira statuses were checked on 24 December.

## 1. Test Summary
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

Each case is counted once from its execution table. Blank statuses are listed as **not recorded**. Wallet is included in 005 and approval in 008. The linked case files give execution dates and revisions for each run.

| Group | Cases | Run 1 pass | Run 1 fail | Run 1 not recorded | Final pass | Final fail | Final not recorded | Bugs in case files |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| [002 Accounts](test-cases/002-accounts.md) | 21 | 21 | 0 | 0 | 21 | 0 | 0 | 0 |
| [003 Requests](test-cases/003-requests.md) | 18 | 15 | 3 | 0 | 18 | 0 | 0 | 4 |
| [005 Proposals and wallet](test-cases/005-proposals.md) | 19 | 18 | 1 | 0 | 19 | 0 | 0 | 1 |
| [006 Agent configuration](test-cases/006-agents.md) | 20 | 20 | 0 | 0 | 20 | 0 | 0 | 1 |
| [007 Administration](test-cases/007-admin.md) | 25 | 25 | 0 | 0 | 25 | 0 | 0 | 0 |
| [008 Test chat](test-cases/008-testchat.md) | 17 | 17 | 0 | 0 | 17 | 0 | 0 | 1 |
| [008 Approval](test-cases/008-testchat.md) | 17 | 16 | 1 | 0 | 17 | 0 | 0 | 1 |
| [009 Delivery](test-cases/009-delivery.md) | 18 | 16 | 2 | 0 | 18 | 0 | 0 | 1 |
| **Total** | **155** | **148** | **7** | **0** | **155** | **0** | **0** | **9** |

The 003 and 008 live-AI runs occurred on 21 and 22 December, later than planned, and used the recorded provider. For 003, some Run 1 cases used an unmerged fix in the working tree. The 005 Run 1 was a replay on an earlier revision; consult its case file for the exact conditions. These differences limit comparisons between runs.

### Automated regression
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

| Suite | Command | Revision | Result |
|---|---|---|---|
| Frontend | `npm test -- --maxWorkers=2 --testTimeout=15000` | `0680128` | 149 passed, 0 failed (31 files); 23 December 2026 |
| Backend (full Windows run) | `pytest -q` | `0680128` | 774 passed, 1 environment failure (Python 3.10 package test) |
| Backend (Windows repeat by module) | pytest in 8 application module suites | `0680128` | 614 passed, 1 packaging test deselected on Windows and run on Linux |
| Python 3.10 packaging (Linux) | `pytest -q tests/modules/delivery/test_package.py::test_the_package_installs_and_answers_on_python_3_10` | `0680128` | 1 passed using an isolated PostgreSQL database and an in-test fake provider |
| Frontend (final `main`) | `npx vitest run` | `ef876d9` | 151 passed, 0 failed (31 files); 24 December 2026, run by M1 |
| Backend (final `main`) | `uv run pytest -q` | `ef876d9` | 776 passed, 0 failed; 24 December 2026, run by M1 |

The backend failure was `test_the_package_installs_and_answers_on_python_3_10`: the first run could not find `uv` on PATH. A separate retry with `uv` on PATH still failed because Python 3.10 was unavailable locally and its download failed DNS resolution. A separate Linux container completed the same test successfully, including package installation on Python 3.10 and an expected answer. Across Windows and Linux, all 775 backend tests passed on this revision.

The team guide schedules the freeze for 17 December 2026 at 18:00 ICT. The last first-parent main commit before that time is 05accab825d5e32521b8b3be2ce54b3af26daac4 (15:32 ICT). This report uses that commit as the best available freeze baseline. The architecture document identifies fe9e26b as its earlier snapshot on the same day. No official freeze tag or contemporaneous run log was found. The first replay was performed on 23 December, followed by a backend repeat from VS Code. [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132) reports 772 backend tests passed for its fix, without establishing it as the required freeze run.

### Code freeze replay
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Suite | Revision | Result |
|---|---|---|
| Frontend | `05accab` | 145 passed, 0 failed across 30 files |
| Backend | `05accab` | 772 passed, 0 failed, including the Python 3.10 package test |
| Backend repeat from VS Code | `05accab` | 772 passed, 0 failed in 274.91 s (4 min 35 s), confirmed by the contributor’s Terminal screenshot |

Bế Trọng Cường (M5) was responsible for the 23 December freeze replay. The initial frontend and backend reruns were performed on his behalf. He then ran the backend suite again from VS Code, as shown in Figure 1.

The frontend ran `npm test -- --maxWorkers=2 --testTimeout=15000`. Both backend runs included the Python 3.10 packaging test. The exact parallel backend replay cannot be reproduced from the repository alone. It used a local Docker runner and the untracked `af102_worker_setup.py` pytest plugin to assign a separate PostgreSQL database to each of four workers.

![VS Code Terminal showing 772 backend tests passed in 274.91 seconds](evidence/af-102/05accab-backend-vscode-terminal.png)

*Figure 1. M5’s backend freeze-baseline repeat on `05accab`. VS Code Terminal recorded 772 tests passed in 274.91 seconds.*

## 2. Bug Report
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

Case-file severities and statuses are listed below. The report also records the AF-94 review finding fixed before Run 1. The two Final-run review findings were fixed under AF-119.

### BUG-002-01 — Registration submits a one-character display name
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-116](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-116) was found during the AF-94 test review and fixed by [PR #141](https://github.com/nvtoan0201-swe/agentforge/pull/141) before Run 1 on `22d92e7`. The Accounts case file records zero defects for its Run 1 and Final run. Jira is **Done**. Suggested severity is Medium for form validation. Related coverage is [TC-002-01](test-cases/002-accounts.md).

On Register, enter a one-character display name and valid values for the other fields, then submit. The expected result is an inline two-character minimum message and zero registration requests. In the boundary replay, Chrome sent one registration request and received HTTP 400 `VALIDATION_FAILED` on `05accab`. On `0680128`, Chrome showed the inline message and sent zero registration requests.

### BUG-003-01 — Offline drafting hangs
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-114](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-114); Medium; case-file status **Verified**; [TC-003-10](test-cases/003-requests.md); fix [PR #135](https://github.com/nvtoan0201-swe/agentforge/pull/135). Answer the first questions, go offline, and submit the last answer. Expected: an error and retry option while retaining answers. Run 1: drafting remained in progress for 90 seconds without an error or retry, then resumed automatically after reconnection. Final: error and retry appeared in under a second; retry succeeded.

### BUG-003-02 — Incomplete JSON prevents brief generation
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-117](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-117); High; case-file status **Verified**; [TC-003-02](test-cases/003-requests.md); fix [PR #143](https://github.com/nvtoan0201-swe/agentforge/pull/143). Submit a need and answer the live AI questions. Expected: a complete brief in a draft. Run 1: the provider response omitted the final brace; the application selected the inner object, returned 502 and showed an error instead of repairing it. Final: a complete brief was recorded. The model response is nondeterministic; see the [Run 1 evidence](evidence/003-requests/tc-002-run1.md).

### BUG-003-03 — Brief promises out-of-scope work
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-118](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-118); Medium; case-file status **Verified**; [TC-003-07](test-cases/003-requests.md); fix [PR #145](https://github.com/nvtoan0201-swe/agentforge/pull/145). Ask for a shopping app, payments and a size chatbot, then answer the questions. Expected: the brief scopes the chatbot and excludes the app and payment system. Run 1: it promised the app and checkout and requested payment API credentials. Final: the app and payments were placed out of scope; see [evidence](evidence/003-requests/tc-007-final.md).

### BUG-005-01 — Cancellation response precedes visible refund
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-115](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-115); Medium; case-file status **Verified**; [TC-005-16](test-cases/005-proposals.md); fix [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132), filed under AF-113. Cancel a project with held escrow and immediately read escrow on a separate connection. Expected: the first read shows REFUNDED and the full amount is returned once without a fee. Run 1 replay: the first read showed HELD and the next read after 100 ms showed REFUNDED; the ledger balanced. Final: the first read showed REFUNDED.

### BUG-006-01 — Intermittent save-to-library 404
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-113](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-113) is Medium and **Verified** in the case file. In [TC-006-09](test-cases/006-agents.md), attach a ready document to a new skill and save it to the library. The save should succeed and show the skill with one document. An earlier attempt returned HTTP 404. Ten subsequent attempts succeeded, and the case file records Run 1 as Pass. [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132) fixed the premature response before the database commit. In the Final run recorded by [PR #154](https://github.com/nvtoan0201-swe/agentforge/pull/154), the save returned HTTP 201 on the first attempt and the skill appeared with its document.

### BUG-008-20 — Project tabs overflow on mobile
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-112](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-112) is Medium and **Verified** in the case file. In [TC-008-42](test-cases/008-testchat.md), open the approval dialog in test chat at 390 × 844 and choose Keep testing. The page and controls should fit without horizontal scrolling. In Run 1, the controls fit but the project tabs extended to 437 px, causing 47 px of overflow. See the [Run 1 screenshot](evidence/008-testchat/tc-042-run1-mobile-overflow.png). After [PR #131](https://github.com/nvtoan0201-swe/agentforge/pull/131), the Final run recorded by [PR #155](https://github.com/nvtoan0201-swe/agentforge/pull/155) passed with a page width of 390 px.

### BUG-009-01 — Public chat starts an account refresh
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

[AF-122](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-122) is Medium and **Verified** in [the Delivery case file](test-cases/009-delivery.md). Open the public assistant through the embedded widget in an incognito window (TC-009-02) or through the direct link in a browser signed in as the seeded client (TC-009-12). The public chat should open without sending an account refresh request.

Both cases failed in Run 1 on `22d92e7`. The anonymous embed sent `POST /api/v1/auth/refresh` and received HTTP 401. The direct link also sent a refresh request while the client was signed in. [PR #156](https://github.com/nvtoan0201-swe/agentforge/pull/156) moved the public routes outside the auth provider. Both cases passed in M3's Final run on `e5e59bf` with zero refresh requests. [PR #157](https://github.com/nvtoan0201-swe/agentforge/pull/157) records both outcomes and the verification.

### BUG-003-04 — Save draft shows the raw deadline validation error
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

[AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119); Low; case-file status **Fixed**; [TC-003-14](test-cases/003-requests.md); fix [PR #161](https://github.com/nvtoan0201-swe/agentforge/pull/161). Enter today’s date as the deadline and select Save draft. The expected behavior is the same inline date check used by Publish. The Final run recorded that the invalid date was rejected and the server’s raw validation message appeared. Jira records the message handling as a defect found during review.

### BUG-008-01 — Test chat offers an example booking number
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

[AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119); Low; case-file status **Fixed**; [TC-008-04](test-cases/008-testchat.md); fix [PR #161](https://github.com/nvtoan0201-swe/agentforge/pull/161). In a live test chat for the booking-status skill, ask about a booking without supplying a number. The agent should ask for the missing number. Jira records a response that also suggested the example value from the action description.

## 3. Traceability
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

| Recorded failed case | Run 1 | Final | Bug | Jira |
|---|---|---|---|---|
| TC-003-02 | Fail | Pass | BUG-003-02 | [AF-117](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-117) |
| TC-003-07 | Fail | Pass | BUG-003-03 | [AF-118](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-118) |
| TC-003-10 | Fail | Pass | BUG-003-01 | [AF-114](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-114) |
| TC-005-16 | Fail | Pass | BUG-005-01 | [AF-115](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-115) |
| TC-008-42 | Fail | Pass | BUG-008-20 | [AF-112](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-112) |
| TC-009-02 | Fail | Pass | BUG-009-01 | [AF-122](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-122) |
| TC-009-12 | Fail | Pass | BUG-009-01 | [AF-122](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-122) |

Each of the nine defects recorded in the case files links to an affected case. The intermittent BUG-006-01 links to TC-006-09. The pre-Run 1 AF-94 review finding BUG-002-01 links to TC-002-01. The table below traces the two findings from review of the Final runs.

| Case | Recorded Run 1 | Recorded Final | Evidence | Defect | Jira |
|---|---|---|---|---|---|
| [TC-003-14](test-cases/003-requests.md) | Pass | Pass | Final-run review identified the raw deadline validation message | [BUG-003-04](#bug-003-04--save-draft-shows-the-raw-deadline-validation-error) | [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119) |
| [TC-008-04](test-cases/008-testchat.md) | Pass | Pass | Final-run review identified a response suggesting an example booking number | [BUG-008-01](#bug-008-01--test-chat-offers-an-example-booking-number) | [AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119) |

## 4. Open Issues and Known Limitations
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

- BUG-003-04 and BUG-008-01 are **Fixed** by [PR #161](https://github.com/nvtoan0201-swe/agentforge/pull/161) ([AF-119](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-119)). They become Verified after the original tester retests TC-003-14 and TC-008-04; TC-008-04 needs a live AI run.
- The Administration desktop comparison TC-007-25 passed with accepted differences from the design boards. The case file explains how the Administration specification and API contract support those differences and includes the desktop evidence. [PR #158](https://github.com/nvtoan0201-swe/agentforge/pull/158)
- Confirm the freeze baseline with the team if there is a separate tag or log. This report ran both automated suites on the last main commit before the scheduled freeze. Original freeze-day logs were not available.
- The Delivery host and widget smoke cases TC-009-01 and TC-009-02 used the fake AI provider. The standalone package case TC-009-13 used a local mock OpenAI-compatible server. The Requests and Test Chat case files record the separate live AI runs.

## 5. Conclusion
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

**The execution exit criterion is met.** All 155 cases have dated Run 1 and Final results and recorded observations. Run 1 records 148 Pass and 7 Fail. Final records 155 Pass and zero Fail. All seven recorded failures link to defects and Jira tasks. The freeze-baseline replay passed 145 frontend and 772 backend tests. The linked Jira defects include no open Critical or High defect as of 24 December.

| Handoff | Status and next action |
|---|---|
| M3, Accounts / Administration / Delivery | All 64 cases have both runs on main through [PR #159](https://github.com/nvtoan0201-swe/agentforge/pull/159), [PR #158](https://github.com/nvtoan0201-swe/agentforge/pull/158) and [PR #157](https://github.com/nvtoan0201-swe/agentforge/pull/157). |
| M1, Agent Configuration / Approval | Final results and defect verifications are on main through [PR #154](https://github.com/nvtoan0201-swe/agentforge/pull/154) and [PR #155](https://github.com/nvtoan0201-swe/agentforge/pull/155). Review the updated report. |
| M5, report and defect tracking | Track the retests of BUG-003-04 and BUG-008-01 and update their status when they are Verified. |

## 6. Archived Supplemental Regression on 23 December 2026
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Superseded by the team case files.** This section preserves the 23 December evidence from revision `0680128` for reference. The Run 1 and Final totals and exit decision use the official execution tables.

The archived TC-009-02 Pass records widget opening, the answer, and iframe removal. M3's official Run 1 on `22d92e7` records Fail because the anonymous embed sent an account refresh request that returned HTTP 401. The case file records Final Pass after PR #156. See [the Delivery results](test-cases/009-delivery.md).

The supplemental checks ran in local Chrome with isolated PostgreSQL databases and seeded demo accounts. Some checks used the API, a separate fixture, or existing automated tests. Pass describes the steps observed in this run. Partial indicates at least one unverified step, fixture, or UI assertion.

| Group | Checked | Pass | Partial | Fail |
|---|---:|---:|---:|---:|
| 002 Accounts | 21 | 20 | 1 | 0 |
| 006 Agent configuration | 20 | 4 | 16 | 0 |
| 007 Administration | 25 | 9 | 16 | 0 |
| 008 Approval | 17 | 17 | 0 | 0 |
| 009 Delivery | 18 | 12 | 5 | 1 |
| **Total** | **101** | **62** | **38** | **1** |

The [sanitized runner log](evidence/af-102/2026-12-23-supplemental-regression.jsonl) collects 156 records from the four JSONL files saved during the 23 December checks. The log retains the source filename, line number, case ID, and recorded outcome for each attempt. The original `counted_in_report` flag identifies the record used in this archive. The export retains retries and omits raw diagnostics and potentially sensitive observations.

### Supplemental Chrome screenshots
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

These Chrome captures are from selected checks on 23 December 2026. The runner log above records all 101 case outcomes.

![Forgot password page with the centered reset form](evidence/af-102/2026-12-23-tc-002-21-forgot-password.png)

*Figure 2. TC-002-21 (Partial). Chrome capture showing the centered password-reset form during the Accounts visual check.*

![Approval dialog with both buttons visible at 390 pixels](evidence/af-102/2026-12-23-tc-008-42-approval-mobile.png)

*Figure 3. TC-008-42 (Pass). Chrome capture of the mobile approval dialog at 390 px. Both controls are visible. The dialog uses seeded demo data.*

![Public chat at 390 pixels showing a grounded answer and the composer](evidence/af-102/2026-12-23-tc-009-17-public-chat-mobile.png)

*Figure 4. TC-009-17 (Pass). Chrome capture of public chat at 390 px, showing the reply, its source, and the message composer.*

### Per-case observations
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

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
