# AgentForge Test Plan

## 1. Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

AgentForge lets clients commission AI agents, test a builder's submission and share the approved agent with customers. This plan defines how Group 10 will test that workflow in Sprint 5, from registration to the first hosted chat. It covers PA5 Section A (AF-93). The test case owners record both runs in their case files. M5 consolidates the results and defects in `docs/test/test-report.md` (AF-102).

The [PA5 assignment, Section A](../requirements/pa5-2026-assignment.pdf) defines the deliverables. The [use case specifications](../requirements/use-cases/), [API contract](../analysis-and-design/api/openapi.yaml) and [PA5 team guide, Sections 3–7](../onboarding/pa5-common.md) define expected behavior, coverage and execution rules.

## 2. Test Objectives and Scope
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

A client must be able to publish a request, select a builder, test a submitted version, request changes or approve it, and use the delivered agent. At each step, check the project state, who can act and what changes in the wallet. A rejected or repeated operation must leave the project and balances consistent.

| Functional group | What to verify |
|---|---|
| Accounts & Profiles | Registration, session recovery and sign-out preserve the correct identity and role. Pending builders have restricted access. |
| AI-assisted Request Posting | **AI 1** asks relevant questions and turns the client's answers into an editable brief. A failed generation leaves the draft recoverable. |
| Proposals & Builder Selection | Eligible builders can submit and withdraw proposals. Only the request owner can select a builder, and selection creates one project. |
| Agent Configuration | A builder can configure documents, skills, handoff rules and actions, then submit a version that the client can test. |
| Test Chat & Approval | **AI 2** selects the relevant skill and grounds answers in uploaded documents. The client can leave notes, request changes and approve the submitted version. |
| Wallet & Escrow | Check top-ups, holds, refunds and transaction history. Approval releases 90% to the builder and 10% to the platform exactly once. |
| Delivery & Reviews | Check public chat, the widget, per-answer charges, usage limits, pausing, downloads and reviews. |
| Administration | Check builder approval, account restrictions, template management, report resolution and the resulting transactions. |

**Exclusions.** The product uses simulated funds and form-based configuration. Real payment gateways, custom builder code plugins, real-time chat, source code export, a store of ready-made agents and model fine-tuning fall outside the [product scope](../../AGENTS.md). The downloadable agent package is in scope. Performance benchmarking and penetration testing require separate workloads and methods. This plan covers functional behavior, including permission checks and documented limits.

## 3. Features to Be Tested
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The team plans **155 distinct manual cases** across eight groups in seven files under `docs/test/test-cases/`. Each group has at least 12 cases. The proposals suite includes wallet operations. The two owners of 008 use separate ID ranges in one file.

| Group | Primary use cases | Related coverage | Case file | Owner | Planned cases |
|---|---|---|---|---|---:|
| 002 Accounts | UC-002-01 Register, UC-002-02 Sign in | UC-002-03 Reload session, UC-002-05 Sign out | `002-accounts.md` | M3 | 21 |
| 003 Requests (AI 1) | UC-003-01 Create request, UC-003-02 Answer AI questions | UC-003-03 Edit draft, UC-003-04 Publish, UC-003-10 Recover from AI failure | [003-requests.md](test-cases/003-requests.md) | M4 | 18 |
| 005 Proposals + 004 Wallet | UC-005-05 Select builder | UC-005-01, UC-005-03, UC-005-04, UC-005-08 and UC-004-02, UC-004-04, UC-004-05, UC-004-07 | `005-proposals.md` | M2 | 19 |
| 006 Agents | UC-006-09 Submit agent version | UC-006-01 through UC-006-08 | [006-agents.md](test-cases/006-agents.md) | M1 | 20 |
| 007 Admin | UC-007-01 Approve or reject builder, UC-007-04 Resolve report | UC-007-02, UC-007-03, UC-007-05 and UC-006-10 | [007-admin.md](test-cases/007-admin.md) | M3 | 25 |
| 008 Test chat (AI 2) | UC-008-01 Test agent in chat | Skill selection, retrieval-augmented generation (RAG), handoff and API actions | [008-testchat.md](test-cases/008-testchat.md), part 1 | M4 | 17 |
| 008 Approval | UC-008-02 Approve agent, UC-008-03 Request changes | UC-008-04 Notes, UC-004-06 Release escrow | [008-testchat.md](test-cases/008-testchat.md), part 2 | M1 | 17 |
| 009 Delivery | UC-009-06 Chat with hosted agent | UC-009-01 through UC-009-05 and UC-009-07 through UC-009-09 | [009-delivery.md](test-cases/009-delivery.md) | M3 | 18 |

Counts come from the design tables at `ec02ac0` plus the proposed [002 design in PR #136](https://github.com/nvtoan0201-swe/agentforge/pull/136) and [005 design in PR #138](https://github.com/nvtoan0201-swe/agentforge/pull/138). Count each ID once, even when a case exercises several use cases. The 008 design uses TC-008-01 through TC-008-17 and TC-008-30 through TC-008-46.

## 4. Test Approach
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Review generated tests.** Each owner checks the existing module and Spec Kit tests against the use cases and API contract. Record the test name, location, assertion, review decision and any correction in *Review of Generated Tests*. Fix incorrect expectations in a separate PR and add cases for missing behavior. Label each manual case `Generated`, `Refined` or `New` and identify its source where applicable.

**Run functional cases.** Follow the documented preconditions, data and steps for each role. Cover normal and alternative paths, invalid and boundary inputs, unauthorized users, system failures and at least one mobile case per group. Compare the visible result with the expected state, transaction or API response. Record the case ID, actual date, Pass or Fail, observed result and any bug ID for each run.

**Evaluate both AI features.** Judge each live response against the case criteria. Wording can vary.

| Live case | Required observations |
|---|---|
| TC-003-02, bakery brief | The brief has a title, goal and scope. It includes a relevant sample question and names the FAQ or price list supplied by the client. The request stays in `DRAFT`. |
| TC-008-01 and TC-008-02, clinic chat | The cleaning answer gives 300,000 VND and cites the matching passage in `clinic-faq.md`. For parking, the agent acknowledges the missing information without inventing a policy. |

Run every live case once in each round. Save the full input and output under `docs/test/evidence/<NNN>-<feature>/` as Markdown or PNG files under 1 MB each. Keep both observations. If either run misses a criterion, mark the case as failed and file a defect.

**Check regressions.** Run the backend and frontend suites in fake mode. M5 records both suites' pass and fail counts and the freeze commit in the test report. Rerun the affected cases after each fix.

## 5. Test Environment and Tools
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Follow the [development setup](../analysis-and-design/dev-setup.md) and [seed data specification](../analysis-and-design/data-model.md). Start each round with a clean, isolated local test database. Record the output of `git rev-parse --short HEAD` in each file's test data section.

| Component | Setup and use |
|---|---|
| Database | In `src/`, use `docker compose down -v` only on the isolated test stack, then `docker compose up -d db` to start PostgreSQL 16 with pgvector. |
| Backend | In `src/backend/`, use Python 3.12 and uv. Run `uv run alembic upgrade head`, then `uv run python scripts/seed.py` and `uv run fastapi dev app/main.py` on port 8000. |
| Seed accounts | Use `admin`, `client1`, `client2`, approved builders `builder1` and `builder2`, and pending builder `builder3`, all at `@agentforge.test`. Apply the extra fixtures specified by each case. |
| Frontend and browser | In `src/frontend/`, use Node.js 22 LTS and npm. Run `npm run dev` and open `http://localhost:5173` in the latest Chrome. Use Chrome DevTools device mode at 390 × 844 for mobile checks. |
| AI provider | Use `AI_MODE=fake` for repeatable functional and automated checks. M4 uses `AI_MODE=live` for the designated brief and chat cases. Keep provider credentials out of evidence. |
| Regression tools | Run `uv run pytest` in `src/backend/` against the separate `agentforge_test` database and `npm test` (Vitest) in `src/frontend/`. |
| Tracking | Use GitHub for commits, case reviews and fixes. Use Jira project AF, Sprint 5 (PA5), to assign and track defects. |

## 6. Test Schedule and Responsibilities
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Planned date in 2026 | Activity and handoff |
|---|---|
| 14–15 December | M5 prepares AF-93. By the evening of 15 December, owners submit case designs for AF-94 through AF-101 for review. |
| 16 December | Run 1 on that morning's `main`. Owners record results and open Jira tasks. M5 checks defect reports and tracks progress. |
| 16–17 December | Module owners fix defects and add regression tests. Testers repeat the failing steps after each merge. |
| 17 December, 18:00 | Code freeze. Only fixes linked to a bug ID may merge afterward. M5 runs the automated suites on the freeze commit that evening. |
| 18 December | Final run on the latest post-freeze `main` with fresh seed data. Owners submit results by 12:00. M5 reconciles failures and defects in AF-102 that evening. |

| Member | Responsibility |
|---|---|
| M1 – Nguyễn Văn Toàn | Own agents and approval (AF-97, AF-100), review the other members' work and decide on defect exceptions. |
| M2 – Dương Văn Phước | Own proposals and wallet (AF-96) and review M1's work. |
| M3 – Nguyễn Thế Phát | Own accounts, administration and delivery (AF-94, AF-98, AF-101). |
| M4 – Nguyễn Minh Quân | Own requests and test chat (AF-95, AF-99), including live AI checks and evidence. |
| M5 – Bế Trọng Cường | Own the plan and report (AF-93, AF-102), monitor defects, run regression suites and check exit criteria. |

## 7. Entry and Exit Criteria
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Entry.** Start a round when the selected `main` revision builds, migrations and seed loading succeed, both automated suites pass and the reviewer has approved the case designs. Confirm the required accounts, fixtures and AI mode before executing each group.

**Exit.** M5 checks all four conditions against the execution tables and Jira.

1. Every approved case has a dated result and an actual observation for both Run 1 and the final run (100% execution).
2. No Critical or High defect remains Open.
3. Every Fail links to at least one bug ID and Jira task. Each defect links back to the affected cases.
4. The test report lists feature and case totals, pass and fail counts per feature and run, automated results, all defects including fixed ones, outstanding limitations and the exit decision.

## 8. Defect Management
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The tester assigns `BUG-<NNN>-<xx>` and creates a Jira **Task** in Sprint 5 (PA5) with label `bug`. Start the summary with the bug ID. Include a description, steps to reproduce, expected and actual results, severity, linked case IDs and available evidence. Assign the module owner, or the tester if ownership is unclear. For 008, M4 uses BUG-008-01 through BUG-008-19 and M1 starts at BUG-008-20.

| Severity | Decision rule |
|---|---|
| Critical | A core flow is blocked, money is lost or a balance is wrong. |
| High | A feature behaves incorrectly but a workaround lets the user continue. |
| Medium | A secondary flow, display or error message is incorrect or confusing. |
| Low | A wording or alignment issue has no functional impact. |

Fix Critical and High defects before the freeze. The owner includes an automated regression test in the fix PR. A defect moves from **Open** to **Fixed** when the PR merges, then to **Verified** when the original tester repeats the failing steps and confirms the expected result. If the failure persists, reopen the defect. **Won't fix** requires a documented reason and M1's approval. M5 retains the Jira link, related cases, fix PR and final status in the bug report.
