# Sprint 3 Planning Meeting

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026
**Project:** AgentForge
**Group:** 10
**Date:** 05/11/2026
**Sprint:** Sprint 3 (PA3)
**Meeting type:** Sprint Planning
**Location / Platform:** Google Meet
**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)
**Note taker:** Bế Trọng Cường

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 08/11/2026 | Nguyễn Văn Toàn | pa3-planning |
| 1.1 | 14/11/2026 | Bế Trọng Cường | docs: add Sprint 3 weekly report (AF-70) |
| 1.2 | 14/11/2026 | Bế Trọng Cường | docs: correct Sprint 3 meeting dates (AF-70) |
| 1.3 | 14/11/2026 | Bế Trọng Cường | Update sprint planning details for Sprint 3 |
| 1.4 | 14/11/2026 | Bế Trọng Cường | Revise sprint planning details and task assignments |
| 1.5 | 14/11/2026 | Bế Trọng Cường | Update sprint planning dates for Sprint 3 |
| 1.6 | 14/11/2026 | Bế Trọng Cường | docs: update Sprint 3 meeting reports (AF-71) |
| 1.7 | 14/11/2026 | Bế Trọng Cường | docs: align Sprint 3 dates and progress with records (AF-71) |

## Attendees
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Member | Name | Present |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Yes |
| M2 | Dương Văn Phước | Yes |
| M3 | Nguyễn Thế Phát | Yes |
| M4 | Nguyễn Minh Quân | Yes |
| M5 | Bế Trọng Cường | Yes |

## Sprint Goal
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Complete the PA3 deliverables: the revised Project Plan and Vision Document with `Changes.md`, the Mermaid use-case diagrams, a use-case specification with UI prototype screenshots for every use case, the Spec Kit implementation of Administration (007) with a narrated video demo, the AI Usage Report and the Weekly Report.

## Decisions
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| # | Decision | Decided by |
|---|---|---|
| 1 | **Deliverables:** sections A to F of `docs/requirements/pa3-2026-assignment.pdf`, packaged as `PA3-Group10.zip` with Markdown sources, PDFs and the git log. | Whole team |
| 2 | **Project Plan:** Update the schedule to reflect the Sprint 3 task assignments (AF-60). | Nguyễn Văn Toàn |
| 3 | **Revisions without TA feedback:** the Project Plan and the Vision Document are revised without waiting for TA feedback on PA2. The revisions complete the sections the PA3 assignment asks for and update information that changed since PA2. | Nguyễn Văn Toàn |
| 4 | **Functional group for Spec Kit (section E):** Administration (007), as set in `docs/onboarding/code/007-admin.md`. Features 002 to 006 are merged and provide the services that 007 calls. If 007 is late, the fallback is 004 Wallet. | Nguyễn Văn Toàn |
| 5 | **Use-case scope:** one specification per use case for all 8 functional groups (002 to 009), not only the implemented ones. The existing files for 002 to 005 are rewritten into the PA3 format (basic flow, all alternative flows, postconditions, special requirements). | Nguyễn Văn Toàn |
| 6 | **Changes.md:** one file `docs/requirements/pa3/Changes.md` with one section per revised document. The authors of AF-59 and AF-60 send their change lists to M5, who writes the file (AF-61). | Nguyễn Văn Toàn |
| 7 | **UI prototypes:** prototype screenshots start from the approved design boards in `docs/analysis-and-design/ui-design/`; screens without a board are drawn in the same style. | Nguyễn Văn Toàn |
| 8 | **Workflow:** one branch and one pull request per task; M1 merges every PR (M2 reviews M1's tasks); M5 proofreads and exports the PDF set. | Whole team |

## Prioritized Task List
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Tasks are listed in priority order. Section letters refer to the PA3 assignment.

| Priority | Jira key | Task | Assignee |
|---|---|---|---|
| 1 | AF-54 | Spec Kit for 007: specify, plan and tasks artifacts in `src/specs/007-administration` (E) | M4 - Nguyễn Minh Quân |
| 1 | AF-55 | 007 backend: `violation_reports` migration and user/builder admin endpoints (E, 7.1 and 7.2) | M2 - Dương Văn Phước |
| 1 | AF-56 | 007 backend: reports, resolve and transactions endpoints (E, 7.3) | M1 - Nguyễn Văn Toàn |
| 1 | AF-57 | 007 frontend: `/admin/builders`, `/admin/users`, `/admin/transactions` (E, 7.0 and 7.4) | M3 - Nguyễn Thế Phát |
| 2 | AF-58 | 007 frontend: `/admin/reports`, `/projects/:id/report`, `/admin/templates` (E, 7.5) | M3 - Nguyễn Thế Phát |
| 2 | AF-59 | Revise the Vision Document: requirements, alternatives and user environments (B) | M2 - Dương Văn Phước |
| 2 | AF-60 | Revise the Project Plan and update the schedule (A) | M1 - Nguyễn Văn Toàn |
| 2 | AF-61 | Write `docs/requirements/pa3/Changes.md` from the A and B revisions (A, B) | M5 - Bế Trọng Cường |
| 3 | AF-62 | Use-case diagrams in Mermaid covering every functional requirement of the Vision Document (C) | M2 - Dương Văn Phước |
| 3 | AF-63 | Use-case specifications for 002 Accounts and 003 Requests in PA3 format (D) | M2 - Dương Văn Phước |
| 3 | AF-64 | Use-case specifications for 004 Wallet, 005 Proposals and 007 Administration in PA3 format (D) | M5 - Bế Trọng Cường |
| 3 | AF-65 | Use-case specifications for 006 Agent Configuration, 008 Test Chat and 009 Delivery in PA3 format (D) | M4 - Nguyễn Minh Quân |
| 4 | AF-66 | UI prototype screenshots for 002, 003, 004, 005 and 007 use cases, linked from each specification (D) | M3 - Nguyễn Thế Phát |
| 4 | AF-67 | UI prototype screenshots for 006, 008 and 009 use cases, linked from each specification (D) | M4 - Nguyễn Minh Quân |
| 5 | AF-68 | Record and upload the narrated video demo of 007 (E, 7.6) | M1 - Nguyễn Văn Toàn |
| 5 | AF-69 | AI Usage Report for Sprint 3 (F) | M5 - Bế Trọng Cường |
| 5 | AF-70 | Weekly Report: Sprint 3 minutes and Jira screenshots (F) | M5 - Bế Trọng Cường |
| 6 | AF-71 | Proofread all PA3 documents and export to PDF | M5 - Bế Trọng Cường |
| 6 | AF-72 | Export git log, remove dependency folders, package `PA3-Group10.zip` and submit | M1 - Nguyễn Văn Toàn |

**Workload per member:**

| Member | Number of tasks |
|---|---|
| Nguyễn Văn Toàn | 4 |
| Dương Văn Phước | 4 |
| Nguyễn Thế Phát | 3 |
| Nguyễn Minh Quân | 3 |
| Bế Trọng Cường | 5 |

All 19 tasks are on the Jira board in the active sprint "Sprint 3 (PA3)".

## Meeting Schedule
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Date | Meeting |
|---|---|
| 05/11/2026 | Sprint 3 Planning |
| 09/11/2026 | Scrum meeting 1 |
| 12/11/2026 | Scrum meeting 2 |
| 14/11/2026 | Sprint 3 Review |

## Actions
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

- M4 merges the 007 Spec Kit artifacts (AF-54) first so that the backend and frontend tasks follow the generated tasks file.
- All 007 code, use-case specifications and the `Changes.md` file are merged before prototypes, the video, proofreading and packaging start.
- Capture a Jira board screenshot at the planning meeting, at each scrum and at the review, and store it in `docs/management/sprint-3/images/`.
- Every member opens a pull request as soon as the task is ready.

## Summary of the Meeting
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The team agreed on the Sprint 3 goal, the PA3 deliverables, task assignments and priorities, the meeting schedule, and the use of Administration (007) for the Spec Kit implementation. The agreed work and dates are recorded in the task list above.

## Jira Planning Illustration
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

![Jira planning illustration](images/04-planning-reconstruction.png)

*Figure 1: Reconstructed Jira planning view used to illustrate the task assignments.*
