# AgentForge Project Plan

**Project Assignment:** PA5-2026 · Group 10

## Revision History
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 17/10/2026 | Nguyễn Văn Toàn | docs: write project organization and risks for PA2 (AF-25) |
| 1.1 | 17/10/2026 | Nguyễn Văn Toàn | docs: write 5-sprint schedule and build plan for PA2 (AF-26) |
| 1.2 | 18/10/2026 | Dương Văn Phước | docs: write two-role project plan overview (AF-24) |
| 1.3 | 18/10/2026 | Dương Văn Phước | docs: restore marketplace project scope (AF-24) |
| 1.4 | 23/10/2026 | Nguyễn Văn Toàn | docs: run approved agents on the platform in the PA2 Vision and Project Plan |
| 1.5 | 09/11/2026 | Nguyễn Văn Toàn | docs: copy project plan from PA2 for PA3 revision (AF-60) |
| 1.6 | 09/11/2026 | Nguyễn Văn Toàn | docs: revise project plan schedule, tasks, risks and builds for PA3 (AF-60) |
| 1.7 | 14/11/2026 | Bế Trọng Cường | docs: align Sprint 3 dates and progress with records (AF-71) |
| 1.8 | 23/12/2026 | Dương Văn Phước | Record final responsibilities, actual sprint and build dates, risks and responses (AF-104) |

## 1. Introduction
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

AgentForge connects clients who need a custom text-based AI agent with builders who configure one. A client tests a specific submission before releasing payment. The platform hosts that approved version, and the client can also run an exported copy independently.

This PA5 plan records what Group 10 delivered through 23 December 2026. It compares the [PA3 plan](../pa3/project-plan.md) with sprint minutes, Jira schedules, merged changes and test records. Section 4 distinguishes scheduled dates, review meetings and software milestones.

## 2. Project Overview
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 2.1 Goals
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

1. Help clients turn a business need into an editable, structured project brief through AI-assisted follow-up questions.
2. Enable builders to configure and revise agents using standard forms, reusable skills, a personal skill library and versioned JSON configurations.
3. Connect requirements, builder selection, client testing, approval, simulated payment release and hosting of the approved agent in one visible workflow.

### 2.2 Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The [final vision](vision-document.md#5-product-features) describes all eight functional groups. The [demo script](../../onboarding/pa5-demo-script.md) uses separate projects so the team can demonstrate different stages without rebuilding each example during the presentation.

| Group | Delivered behavior | Evidence |
|---|---|---|
| 002 Accounts & Profiles | Clients and builders register and sign in. Admin approval controls builder participation. | [Account cases](../../test/test-cases/002-accounts.md) |
| 003 AI-assisted Request Posting | The client answers clarifying questions, edits the private brief, sets a budget and deadline and publishes it. | [Request cases](../../test/test-cases/003-requests.md) |
| 004 Wallet & Escrow | Demo credit funds a hold. Approval pays 90% to the builder and records a 10% fee. Cancellation before the first submission refunds the client. | [Wallet rules](../use-cases/004-wallet.md) |
| 005 Proposals & Builder Selection | Approved builders submit quotes. Selecting one creates a funded project and closes competing offers. | [Selection and escrow cases](../../test/test-cases/005-proposals.md) |
| 006 Agent Configuration | Builders use templates or blank drafts, reuse skills, attach documents, configure actions and handoff, preview and submit immutable versions. | [Configuration cases](../../test/test-cases/006-agents.md) |
| 007 Administration | Admins manage access and templates, inspect transactions and resolve reports by refund, release or dismissal. | [Administration cases](../../test/test-cases/007-admin.md) |
| 008 Test Chat & Approval | Clients test the latest version against its documents, leave notes, request up to two revisions or approve it. | [Test chat and approval cases](../../test/test-cases/008-testchat.md) |
| 009 Delivery & Reviews | Clients manage a hosted link and widget, limits, usage, conversations and ZIP export. Both parties can review the collaboration. | [Delivery cases](../../test/test-cases/009-delivery.md) |

The two AI features address different decisions. Brief generation helps the client define the job before hiring. Knowledge-grounded test chat helps the client decide whether the submission meets that brief. The clinic example exercises document retrieval and a simulated booking lookup. A separate bakery agent demonstrates public sharing and usage charges.

The scope excludes real payments, builder-supplied code, real-time project messaging, application source export, a ready-made agent store and model fine-tuning.

### 2.3 Deliverables
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Assignment | Output and record |
|---|---|
| PA1 | [Team contract](../../management/team-contract.md), [proposal](../project-proposal.md) and [survey](../app-survey/app-survey.md). |
| PA2 | Initial [vision](../pa2/vision-document.md) and [plan](../pa2/project-plan.md), tool setup and training. |
| PA3 | [Revised requirements](../pa3/Changes.md), [use cases](../use-cases/use-case-model.md), prototypes and Administration. |
| PA4 | [Architecture and deployment views](../../analysis-and-design/software-architecture.md), test chat, approval and delivery. |
| PA5 | Final requirements and design revisions, [test plan](../../test/test-plan.md), [case records](../../test/test-cases/), defect fixes and [demo preparation](../../onboarding/pa5-demo-script.md). |

The software includes a web marketplace and a downloadable agent. The ZIP contains `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`. The [PA5 checklist](../../onboarding/pa5-common.md) assigns the test summary, team reflection, AI usage reports, PDF export and submission package separately.

### 2.4 Assumptions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The marketplace uses simulated balances. Live brief generation, client tests and hosted chat require a platform provider account. Draft preview uses the builder's key. The optional [exported runner](../../../src/backend/app/modules/delivery/package/templates/README.md) requires Python 3.10 or newer and the client's own compatible provider. For repeatable tests the team can select a fake model. In client test chat, business actions use mock responses even with a live model.

## 3. Project Organization
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

### 3.1 Team Structure and Roles
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

All five members worked across the stack. The [team roster](../../../README.md#team) defines area leads and backups. The [Sprint 4 plan](../../management/sprint-4/sprint-planning.md) and [PA5 assignments](../../onboarding/pa5-common.md) show how those roles translated into work.

| Member | Lead role | Final responsibilities | Backup |
|---|---|---|---|
| M1 – Nguyễn Văn Toàn | Team Lead / Scrum Master | Architecture, integration and releases. Implemented approval and package export. Owned configuration and approval cases, architecture updates and demo coordination. | M4 |
| M2 – Dương Văn Phước | Product / Requirements | Marketplace and delivery management, container, component and deployment diagrams, selection and escrow tests, team reflection coordination and final vision and plan. | M5 |
| M3 – Nguyễn Thế Phát | UI/UX | Frontend, client test chat, public chat page and widget. Owned accounts, administration and delivery cases. | M2 |
| M4 – Nguyễn Minh Quân | AI / Technical | AI runtime, hosted chat and usage charging. Owned live brief and retrieval tests and final use-case updates. | M1 |
| M5 – Bế Trọng Cường | Documentation / QA | Test planning and reporting, sprint records, AI usage reports, proofreading and PDF export. | M3 |

M1 coordinates merges and submission. M2 reviews M1's tasks. M1 reviews the other members' tasks, with M5 providing proofreading comments.

### 3.2 Risk Management
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

| Risk encountered | Impact and response | Evidence |
|---|---|---|
| Reporting depended on late inputs in Sprint 2. | AF-42 and AF-43 waited for teammates. The board lagged behind merges. The review called for earlier input deadlines and evidence captured at the event. The PA5 schedule gave individual contributions a separate deadline. | [Sprint 2 review](../../management/sprint-2/sprint-review.md), [PA5 schedule](../../onboarding/pa5-common.md) |
| Administration depended on four other areas in a short Sprint 3. | The team built 002–006 before implementing 007. M2 handled users and builders, M1 handled reports and transactions, and M3 built the screens. The team merged the administration services on 10 November. | [Sprint 3 planning](../../management/sprint-3/sprint-planning.md), [review](../../management/sprint-3/sprint-review.md) |
| The Spec Kit workflow began after the first five groups. | The team retained the earlier design guides for 002–006 and used specification, plan and task files for 007–009. The demo script explains that distinction. | [Spec Kit artifacts](../../../src/specs/), [demo script](../../onboarding/pa5-demo-script.md) |
| Shared deployment data delayed parallel work in Sprint 4. | AF-78 separated the migration and approval handler ([#99](https://github.com/nvtoan0201-swe/agentforge/pull/99)) from management ([#107](https://github.com/nvtoan0201-swe/agentforge/pull/107)). Widget and export merges still missed the 26 November freeze. The review recommended earlier integration and time for verification. | [Sprint 4 review](../../management/sprint-4/sprint-review.md) |
| A successful response could precede the database commit. | Saving a skill or reading a refund immediately could show stale data. AF-113 moved the commit before the response and also addressed AF-115. TC-005-16 verified the refund on 18 December. | [PA5 changes](Changes.md), [escrow retest](../../test/test-cases/005-proposals.md) |
| Brief generation could stall offline, return incomplete JSON or promise an entire shopping app. | AF-114 surfaced the offline error. AF-117 repaired malformed output once. AF-118 restricted the brief to the agent. TC-003-10, TC-003-02 and TC-003-07 passed on 22 December. | [Request execution records](../../test/test-cases/003-requests.md) |
| Small screens and inconsistent validation interrupted users. | AF-112 corrected overflowing project tabs at 390 px. AF-116 aligned the display-name minimum with the two-character API rule. These are merged fixes. The test records track retest status separately. | [PA5 changes](Changes.md), [approval cases](../../test/test-cases/008-testchat.md) |

## 4. Project Plan
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

### 4.1 Process
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The team used one Scrum sprint per assignment. Planning assigned owners and dependencies, Scrum meetings surfaced obstacles, and reviews compared working software and documents with the plan. Jira tracked scope and dates. Git records when a change reached `main`.

The team split work that needed an early dependency or a separate review. For instance, AF-96 used [#138](https://github.com/nvtoan0201-swe/agentforge/pull/138) for case design and [#139](https://github.com/nvtoan0201-swe/agentforge/pull/139) for results. The [test plan](../../test/test-plan.md) defines how to record a defect and verify a fix.

### 4.2 Sprint Tasks
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The tables retain the PA3 task lists for Sprints 2 and 3. Due dates are planning commitments. Section 4.3 gives the dates of the work and reviews.

**Sprint 1 (PA1)**

The [first backlog](../../management/sprint-1/sprint-planning.md) covered Jira and repository setup, individual tool access, the team contract, the proposal and surveys of Project Hunter and Agent.ai. The team used these findings to define the marketplace scope.

**Sprint 2 (PA2)**

| Jira key | Task | Owner | Due |
|---|---|---|---|
| AF-24 | Project Plan: introduction and project overview | M2 | 18/10 |
| AF-25 | Project Plan: project organization and risks | M1 | 18/10 |
| AF-26 | Project Plan: 5-sprint schedule and build plan | M1 | 18/10 |
| AF-27 | Initialize Spec Kit in `src/` and open PR | M1 | 18/10 |
| AF-28 | Spec Kit constitution for AgentForge | M4 | 18/10 |
| AF-29 | Spec Kit training: M1 | M1 | 18/10 |
| AF-30 | Spec Kit training: M2 | M2 | 18/10 |
| AF-31 | Spec Kit training: M3 | M3 | 18/10 |
| AF-32 | Spec Kit training: M4 | M4 | 18/10 |
| AF-33 | Spec Kit training: M5 | M5 | 18/10 |
| AF-34 | Vision Document: introduction and references | M5 | 18/10 |
| AF-35 | Vision Document: problem and product position statements | M2 | 18/10 |
| AF-36 | Vision Document: stakeholders and users | M3 | 18/10 |
| AF-37 | Vision Document: product overview | M4 | 18/10 |
| AF-38 | Vision Document: product features (non-AI) | M2 | 19/10 |
| AF-39 | Vision Document: AI feature descriptions | M4 | 18/10 |
| AF-40 | Vision Document: workflow diagrams (Mermaid) | M3 | 19/10 |
| AF-41 | Vision Document: non-functional requirements | M3 | 19/10 |
| AF-42 | AI Usage Report for Sprint 2 | M5 | 19/10 |
| AF-43 | Weekly Report: Sprint 2 minutes and Jira screenshots | M5 | 19/10 |
| AF-44 | Proofread all PA2 documents and export to PDF | M5 | 20/10 |
| AF-45 | Export git log, package PA2-Group zip and submit | M1 | 20/10 |
| AF-47 | Setup GitHub for PA2 | M1 | 17/10 |
| AF-48 | Update onboarding guides and review rules | M1 | 17/10 |

**Sprint 3 (PA3)**

The tasks come from the Sprint 3 Planning meeting (`docs/management/sprint-3/sprint-planning.md`), in priority order. The letter in brackets is the section of the PA3 assignment.

| Jira key | Task | Owner | Start | Due |
|---|---|---|---|---|
| AF-54 | Spec Kit for 007: specify, plan and tasks artifacts in `src/specs/007-administration` (E) | M4 | 08/11 | 09/11 |
| AF-55 | 007 backend: `violation_reports` migration and user/builder admin endpoints (E) | M2 | 08/11 | 10/11 |
| AF-56 | 007 backend: reports, resolve and transactions endpoints (E) | M1 | 08/11 | 10/11 |
| AF-57 | 007 frontend: `/admin/builders`, `/admin/users`, `/admin/transactions` (E) | M3 | 08/11 | 10/11 |
| AF-58 | 007 frontend: `/admin/reports`, `/projects/:id/report`, `/admin/templates` (E) | M3 | 09/11 | 10/11 |
| AF-59 | Revise the Vision Document: requirements, alternatives and user environments (B) | M2 | 08/11 | 09/11 |
| AF-60 | Revise the Project Plan and update the schedule (A) | M1 | 08/11 | 09/11 |
| AF-61 | Write `docs/requirements/pa3/Changes.md` from the A and B revisions (A, B) | M5 | 09/11 | 10/11 |
| AF-62 | Use-case diagrams in Mermaid covering every functional requirement of the Vision Document (C) | M2 | 08/11 | 09/11 |
| AF-63 | Use-case specifications for 002 Accounts and 003 Requests (D) | M2 | 09/11 | 10/11 |
| AF-64 | Use-case specifications for 004 Wallet, 005 Proposals and 007 Administration (D) | M5 | 08/11 | 10/11 |
| AF-65 | Use-case specifications for 006 Agent Configuration, 008 Test Chat and 009 Delivery (D) | M4 | 09/11 | 10/11 |
| AF-66 | UI prototype screenshots for 002, 003, 004, 005 and 007 use cases (D) | M3 | 10/11 | 11/11 |
| AF-67 | UI prototype screenshots for 006, 008 and 009 use cases (D) | M4 | 10/11 | 11/11 |
| AF-68 | Record and upload the narrated video demo of 007 (E) | M1 | 11/11 | 11/11 |
| AF-69 | AI Usage Report for Sprint 3 (F) | M5 | 08/11 | 11/11 |
| AF-70 | Weekly Report: Sprint 3 minutes and Jira screenshots (F) | M5 | 08/11 | 11/11 |
| AF-71 | Proofread all PA3 documents and export to PDF | M5 | 11/11 | 11/11 |
| AF-72 | Export git log, remove dependency folders, package `PA3-Group10.zip` and submit | M1 | 11/11 | 11/11 |

**Sprint 4 (PA4) and Sprint 5 (PA5)**

| Sprint | Jira work | Responsibility |
|---|---|---|
| 4 | AF-74–AF-81 | M1 and M4 specified 008 and 009. M1 and M3 built test chat. M2 built deployment management, M4 implemented hosted chat, M3 built the widget and M1 implemented the export. |
| 4 | AF-82–AF-91 | Architecture, use-case alignment, demo and submission work followed the [Sprint 4 assignments](../../management/sprint-4/sprint-planning.md). |
| 5 | AF-92–AF-102 | M1 prepared the guides. M5 coordinated testing. M1–M4 designed and ran cases for the eight groups, with wallet and proposals tested together. |
| 5 | AF-103–AF-111 | M2 coordinated reflections and updated the vision and plan. M4 updated use cases. M1 owned architecture, demo and packaging. M5 owned reporting and proofreading. |
| 5 | AF-112–AF-118 | The team corrected UI, transaction timing and brief-generation defects. Section 3.2 records the responses. |

### 4.3 Schedule
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

Dates use Vietnam time (UTC+7) in 2026. The Jira column shows each sprint's start and scheduled end. Review dates come from meeting minutes. An administrative board closure can occur well after the work it represents.

| Sprint | Jira window | Recorded activity |
|---|---|---|
| 1 · PA1 | [10–17 Oct](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-7) | [Planning](../../management/sprint-1/sprint-planning.md) on 10 Oct. [Review](../../management/sprint-1/sprint-review.md) on 16 Oct. |
| 2 · PA2 | [17–24 Oct](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-24) | [Planning](../../management/sprint-2/sprint-planning.md) on 16 Oct. [Review](../../management/sprint-2/sprint-review.md) on 19 Oct. The board snapshot followed on 21 Oct. |
| 3 · PA3 | [8–11 Nov, then 8–12 Nov](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-59) | [Planning](../../management/sprint-3/sprint-planning.md) on 5 Nov. Jira records a second Sprint 3 entry. [Builder preview](https://github.com/nvtoan0201-swe/agentforge/pull/87) merged on 13 Nov. The [review](../../management/sprint-3/sprint-review.md) took place on 14 Nov. |
| 4 · PA4 | [24–26 Nov](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-78) | [Planning](../../management/sprint-4/sprint-planning.md) on 24 Nov. [Review and demo](../../management/sprint-4/sprint-review.md) on 27 Nov. Delivery management merged on 28 Nov. |
| 5 · PA5 | [14–19 Dec](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-104) | Feature freeze on 17 Dec. Escrow retest on 18 Dec. Live AI retests on 22 Dec. The team merged [brief results](https://github.com/nvtoan0201-swe/agentforge/pull/149) and [test-chat results](https://github.com/nvtoan0201-swe/agentforge/pull/150) on 23 Dec. |

Sprint 5 was still active in Jira at the 23 December cutoff. The [PA5 calendar](../../onboarding/pa5-common.md) scheduled the final run for 18 December. Actual run dates differ by case. The 19 December target is not evidence of submission.

### 4.4 Build Plan
> Performed by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The following milestones identify revisions on `main`. Sprints 1 and 2 focused on requirements and setup. Implementation of the foundation and 002–006 began between Sprints 2 and 3.

| Milestone | Date and revision | Capability available for review |
|---|---|---|
| Build 1 | [8 Nov · 9e20127](https://github.com/nvtoan0201-swe/agentforge/commit/9e20127) | Accounts, briefs, wallet, proposals and configuration through submission. |
| Build 2 | [10 Nov · 7cc72a4](https://github.com/nvtoan0201-swe/agentforge/commit/7cc72a4) | Administration screens and services, including reports, dispute decisions and transaction inspection. |
| Build 3 | [28 Nov · 10d98f9](https://github.com/nvtoan0201-swe/agentforge/commit/10d98f9) | Test chat, approval, hosted delivery, widget, reviews and optional export completed the eight groups. |
| PA5 software baseline | [22 Dec · 1916056](https://github.com/nvtoan0201-swe/agentforge/commit/1916056) | Includes the Sprint 5 fixes through AF-118. The later [23 Dec snapshot](https://github.com/nvtoan0201-swe/agentforge/commit/0680128) includes further test evidence with the same application source. |

Use the [installation guide](../../../README.md#installation-and-running) to reproduce the environment. The [case records](../../test/test-cases/) identify the revisions actually tested. The milestone dates above do not imply that all cases ran on a single build.

## 5. Changes from PA3
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- Replaced PA3 forecasts with the eight delivered groups and each member's final responsibilities.
- Added Sprint 1, 4 and 5 work alongside the PA3 task lists. Distinguished Jira windows from meeting, merge and retest dates and identified builds by commit.
- Replaced the provisional risk responses with observed integration delays, the actual Spec Kit boundary and documented Sprint 5 fixes and retests.
