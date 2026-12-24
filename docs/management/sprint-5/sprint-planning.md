# Sprint 5 Planning Meeting

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project assignment:** PA5-2026  
**Project:** AgentForge  
**Group:** 10  
**Date:** 14 December 2026, 20:00 (Vietnam time)  
**Sprint:** Sprint 5 (PA5), 14–19 December 2026  
**Meeting type:** Sprint Planning  
**Location / Platform:** Google Meet  
**Facilitator:** M1 - Nguyễn Văn Toàn (Team Lead)  
**Report owner:** M5 - Bế Trọng Cường

The [PA5 onboarding guide][pa5] records the sprint plan. It merged at 19:54 on 14 December (Vietnam time). The team kept the task assignments and deadlines in the plan. [PR #116][116]

## Revision History
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Version | Date | Description |
|---|---|---|
| 0.1 | 23 December 2026 | AF-109 draft based on the dated PA5 plan. |
| 0.2 | 24 December 2026 | Confirmed attendance and checked the milestone dates against the PA5 plan. |
| 0.3 | 24 December 2026 | Added the source and verification date to the backlog image caption. |
| 0.4 | 24 December 2026 | Removed the backlog illustration and retained the planning status table. |
| 0.5 | 24 December 2026 | Added Jira issue history for AF-92 as evidence for the planning status table. |

## Attendees
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Member | Name | Attendance |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Present |
| M2 | Dương Văn Phước | Present |
| M3 | Nguyễn Thế Phát | Present |
| M4 | Nguyễn Minh Quân | Present |
| M5 | Bế Trọng Cường | Present |

## Sprint Goal
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Validate AgentForge's core workflows and both AI features through functional testing, review the generated tests, record and retest defects, and prepare the final documents, product demo and PA5 submission.

## Decisions Recorded in the Sprint Plan
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

- Cover eight test workstreams, with at least 12 designed cases per workstream. Review the generated tests against the use-case specifications and fill gaps with manual cases.
- Use a clean database for Run 1 and the final run. Use live AI for the AI brief and RAG cases and record their inputs and outputs.
- Track failed cases against Jira defects. Prioritize Critical and High defects before the planned code freeze at 18:00 on 17 December. After the freeze, accept fixes linked to recorded defects.
- Prepare the demo and final use cases, architecture, project documents, reflective report, AI usage report and weekly report in parallel. Hand the PDFs to M1 for packaging. [PA5 work breakdown and schedule][pa5]

## Prioritized Task List
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The work below is grouped by dependency. Due dates are from the sprint plan.

| Priority | Jira | Work | Owner | Planned due |
|---|---|---|---|---|
| 1. Setup | AF-92 | Publish the PA5 work breakdown and onboarding | M1 | 14 Dec |
| 1. Setup | AF-93 | Write the PA5 test plan | M5 | 15 Dec |
| 2. Testing | AF-94 | Design and run account registration and sign-in cases | M3 | 18 Dec |
| 2. Testing | AF-95 | Design and run AI brief generation cases | M4 | 18 Dec |
| 2. Testing | AF-96 | Design and run builder selection and wallet/escrow cases | M2 | 18 Dec |
| 2. Testing | AF-97 | Design and run agent configuration and version submission cases | M1 | 18 Dec |
| 2. Testing | AF-98 | Design and run builder approval and report resolution cases (UC-007-01 and UC-007-04) | M3 | 18 Dec |
| 2. Testing | AF-99 | Design and run RAG test-chat cases | M4 | 18 Dec |
| 2. Testing | AF-100 | Design and run approval, change request and note cases | M1 | 18 Dec |
| 2. Testing | AF-101 | Design and run hosted chat, widget and review cases | M3 | 18 Dec |
| 2. Testing | AF-102 | Consolidate test results, defects and retests | M5 | 18 Dec |
| 3. Final documents and demo | AF-103 | Compile the reflective report | M2 and team | 18 Dec |
| 3. Final documents and demo | AF-104 | Finalize the Vision Document and Project Plan | M2 | 18 Dec |
| 3. Final documents and demo | AF-105 | Finalize the use-case model, specifications and change report | M4 | 18 Dec |
| 3. Final documents and demo | AF-106 | Finalize the architecture and design documents | M1 | 18 Dec |
| 3. Final documents and demo | AF-107 | Prepare the demo script, data and rehearsal | M1 | 18 Dec |
| 4. Submission | AF-108 | Compile Sprint 5 and project-wide AI usage reports | M5 | 19 Dec, 12:00 |
| 4. Submission | AF-109 | Compile the Sprint 5 weekly report | M5 | 19 Dec, 12:00 |
| 4. Submission | AF-110 | Proofread PA1–PA5 and export PDFs | M5 | 19 Dec, 15:00 |
| 4. Submission | AF-111 | Export the Git log, package and submit PA5 | M1 | 19 Dec |

## Meeting Schedule
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Meeting | Scheduled date | Planned focus |
|---|---|---|
| Planning | 14 December, 20:00 | Scope, owners, dependencies and deadlines |
| [Scrum 1](scrum-meetings.md#scrum-1-16-december-2026) | 16 December, morning | Case readiness, first execution and bug triage |
| [Scrum 2](scrum-meetings.md#scrum-2-17-december-2026) | 17 December, morning | Run 1 progress, fixes and code freeze |
| [Sprint Review](sprint-review.md) | 19 December | Review sprint results and record lessons |

## Actions
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Planned action | Owner | Target |
|---|---|---|
| Publish the test plan and submit test designs for review | M5 and test owners | 15 December |
| Run the initial tests and file defects with case IDs | Test owners | 16 December |
| Triage fixes for code freeze and send reflective and AI usage notes | M1 and team | 17 December |
| Run the final checks and open the results PRs | Test owners | 18 December, 12:00 |
| Consolidate test results and rehearse the demo | M5 and team | 18 December, evening |
| Complete the weekly and AI usage reports | M5 | 19 December, 12:00 |
| Deliver the final PDFs to M1 | M5 | 19 December, 15:00 |
| Package and submit PA5 | M1 | 19 December, evening |

## Summary of the Meeting
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

The planned order was case design and review, Run 1 on 16 December, defect triage and code freeze on 17 December, final checks and demo rehearsal on 18 December, and Review and submission on 19 December.

## Jira Status at Planning
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Jira issue history for AF-92 through AF-111 at 20:00 on 14 December (Vietnam time).

| Status | Jira issues |
|---|---|
| Done | — |
| In Review | AF-92 |
| To Do | AF-93, AF-94, AF-95, AF-96, AF-97, AF-98, AF-99, AF-100, AF-101, AF-102, AF-103, AF-104, AF-105, AF-106, AF-107, AF-108, AF-109, AF-110, AF-111 |

![Jira issue history for AF-92](images/2026-12-14-planning-af-92-history.png)

*Sprint Planning, 14 December 2026. The screenshot shows the Jira issue history for [AF-92](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-92) after the meeting. AF-92 entered In Review at 19:39, before Planning at 20:00.*

[pa5]: https://github.com/nvtoan0201-swe/agentforge/blob/c74a56e/docs/onboarding/pa5-common.md
[116]: https://github.com/nvtoan0201-swe/agentforge/pull/116
