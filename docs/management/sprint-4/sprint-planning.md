# Sprint 4 Planning Meeting

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA4-2026
**Project:** AgentForge
**Group:** 10
**Date:** 24/11/2026
**Time:** 21:00-21:45
**Sprint:** Sprint 4 (PA4)
**Meeting type:** Sprint Planning
**Location / Platform:** Google Meet
**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)
**Note taker:** Bế Trọng Cường
**Basis:** The planning draft records the sprint goals and task assignments. Attendance and meeting times were confirmed. The Jira screenshot shows task assignments and progress.

<!-- Preparation note: The user confirmed that all five members attended and that the meeting used the same time as the prior Planning meeting. The decisions and task assignments are in the existing Planning draft; the user supplied the associated Jira image. No direct record of the spoken discussion was supplied. -->

<!-- Prepared from the Sprint 4 task plan and Jira issue list. The user identified
     the supplied backlog image as the Planning image; its original capture time
     is not embedded in the PNG. The user requested the prior meeting's hour;
     the prior Planning record also used Google Meet. The user confirmed
     attendance; the spoken discussion was not supplied. -->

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

Complete the PA4 deliverables: the Spec Kit implementation of Test Chat & Approval (008) and Delivery & Reviews (009) with the generated tests and a narrated video demo, the software architecture document (tech stack, C4 Levels 1 to 3 and the deployment diagram), `Changes.md` with the revised use-case specifications, the AI Usage Report and the Weekly Report. The sprint runs from 24/11 to 26/11/2026.

## Decisions
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| # | Decision | Decided by |
|---|---|---|
| 1 | **Deliverables:** sections A to F of `docs/requirements/pa4-2026-assignment.pdf`, packaged as `PA4-Group10.zip` with Markdown sources, PDFs, the git log, the source code and the Spec Kit artifacts. | Whole team |
| 2 | **Functional groups for Spec Kit (section E):** Test Chat & Approval (008) and Delivery & Reviews (009), as planned in the Project Plan for Sprint 4. Both reuse the agent runtime and the wallet usage service that are already merged. | Nguyễn Văn Toàn |
| 3 | **Parallel Spec Kit work:** each feature has one Spec Kit author (008: M1, 009: M4). The `tasks.md` of each feature is split into phases named after the Jira tasks, so that each member implements only their own phase. | Nguyễn Văn Toàn |
| 4 | **PA2 feedback on AI cost:** feature 009 records the prompt and completion tokens of every hosted answer, and the measured cost per answer is compared with the price charged to the client in `architecture.md` Section 5.3 (AF-79). | Nguyễn Văn Toàn |
| 5 | **Architecture document:** one file `docs/analysis-and-design/software-architecture.md` with six sections (tech stack, C4 Levels 1 to 3, deployment), written in Mermaid flowcharts with C4-style labels. The Level 2, Level 3 and deployment diagrams are checked against the code after the code freeze, because the assignment penalises any inconsistency. | Nguyễn Văn Toàn |
| 6 | **Section A without TA feedback:** the TA feedback on PA3 has not arrived yet. The 008 and 009 use-case specifications are aligned with the implemented features, and `docs/requirements/pa4/Changes.md` records every change. TA feedback is applied if it arrives before 26/11. | Nguyễn Văn Toàn |
| 7 | **Code freeze:** 12:00 on 26/11/2026. After it only bug fixes are merged; the video, the final diagrams, the PDFs and the package are produced from that state. | Whole team |
| 8 | **Workflow:** one branch and one pull request per task; M1 merges every PR (M2 reviews M1's tasks); every member sends AI usage notes to M5 by the evening of 25/11. | Whole team |

## Prioritized Task List
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Tasks are listed in priority order. Section letters refer to the PA4 assignment.

| Priority | Jira key | Task | Assignee | Due date |
|---|---|---|---|---|
| 1 | AF-74 | Spec Kit for 008: specify, plan and tasks artifacts in `src/specs/008-test-chat-approval` (E) | M1 - Nguyễn Văn Toàn | 24/11/2026 |
| 1 | AF-75 | Spec Kit for 009: specify, plan and tasks artifacts in `src/specs/009-delivery-reviews` (E) | M4 - Nguyễn Minh Quân | 24/11/2026 |
| 1 | AF-76 | 008 backend: chat sessions, messages, approve, request changes and notes (E) | M1 - Nguyễn Văn Toàn | 25/11/2026 |
| 1 | AF-77 | 008 frontend: `/projects/:id/chat` (E) | M3 - Nguyễn Thế Phát | 25/11/2026 |
| 1 | AF-78 | 009 deployment management: migration, `ProjectApproved` handler, settings, visitor conversations, reviews and `/projects/:id/delivery` (E) | M2 - Dương Văn Phước | 25/11/2026 |
| 1 | AF-79 | 009 hosted chat backend: public endpoints, live API actions, usage charging, daily limits and token usage (E) | M4 - Nguyễn Minh Quân | 25/11/2026 |
| 2 | AF-80 | 009 public chat page `/a/:publicKey` and `widget.js` (E) | M3 - Nguyễn Thế Phát | 26/11/2026 |
| 2 | AF-81 | 009 agent package download (E) | M1 - Nguyễn Văn Toàn | 26/11/2026 |
| 2 | AF-82 | Software architecture: tech stack and C4 Level 1 System Context (B) | M5 - Bế Trọng Cường | 25/11/2026 |
| 2 | AF-83 | C4 Level 2 Container and Level 3 Component diagrams for the backend and frontend (C) | M2 - Dương Văn Phước | 26/11/2026 |
| 3 | AF-84 | Deployment diagram (D) | M2 - Dương Văn Phước | 26/11/2026 |
| 3 | AF-85 | Align the 008 and 009 use-case specifications with the implemented features (A) | M4 - Nguyễn Minh Quân | 26/11/2026 |
| 3 | AF-86 | `Changes.md` and TA feedback revisions (A) | M5 - Bế Trọng Cường | 26/11/2026 |
| 3 | AF-87 | Record and upload the narrated video demo of 008 and 009 (E) | M1 - Nguyễn Văn Toàn | 26/11/2026 |
| 4 | AF-88 | AI Usage Report for Sprint 4 (F) | M5 - Bế Trọng Cường | 26/11/2026 |
| 4 | AF-89 | Weekly Report: Sprint 4 minutes and Jira screenshots (F) | M5 - Bế Trọng Cường | 26/11/2026 |
| 5 | AF-90 | Proofread all PA4 documents and export to PDF | M5 - Bế Trọng Cường | 26/11/2026 |
| 5 | AF-91 | Export git log, remove dependency folders, package `PA4-Group10.zip` and submit | M1 - Nguyễn Văn Toàn | 26/11/2026 |

**Workload per member:**

| Member | Number of tasks |
|---|---|
| Nguyễn Văn Toàn | 5 |
| Dương Văn Phước | 3 |
| Nguyễn Thế Phát | 2 |
| Nguyễn Minh Quân | 3 |
| Bế Trọng Cường | 5 |

All 18 tasks are on the Jira board in the sprint "Sprint 4 (PA4)".

## Meeting Schedule
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Date | Meeting | Time |
|---|---|---|
| 24/11/2026 | Sprint 4 Planning | 21:00-21:45 |
| 25/11/2026 | Scrum meeting 1 | 21:00-21:45 |
| 26/11/2026 | Scrum meeting 2 and Sprint 4 Review (joint session) | 21:00-21:45 |

## Actions
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

- M1 and M4 merge the 008 and 009 Spec Kit artifacts (AF-74, AF-75) on 24/11 so that implementation starts on the morning of 25/11.
- M5 merges the skeleton of `software-architecture.md` on 24/11 so that M2 can write the Level 2, Level 3 and deployment sections.
- M2 merges the 009 migration and models first (AF-78) because AF-79 and AF-81 build on them.
- All code is merged before the code freeze at 12:00 on 26/11; the diagrams are then checked against the merged code.
- Capture a Jira board screenshot at the planning meeting, at each scrum and at the review, and store it in `docs/management/sprint-4/images/`.

## Summary of the Meeting
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The planning record assigns 18 Jira tasks (AF-74 to AF-91) across five members. It prioritizes the two Spec Kit artifacts before implementation, followed by a 26/11 code freeze and final documentation. The supplied Jira image shows AF-74 and AF-75 In Review while the other Sprint 4 tasks remain To Do. The record does not document any additional decision from the spoken discussion.

## Jira Board Screenshot
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The Planning backlog shows all 18 tasks (AF-74 to AF-91), their assignees and statuses. AF-74 and AF-75 are In Review; AF-76 to AF-91 are To Do.

![Sprint 4 Jira backlog at Planning](images/2026-11-24-sprint-planning-jira-board.png)

*Figure 1: Jira backlog supplied for Sprint 4 Planning, showing assignments and progress for AF-74 to AF-91.*
