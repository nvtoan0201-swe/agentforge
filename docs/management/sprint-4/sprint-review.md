# Sprint Review - Sprint 4

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA4-2026

**Project:** AgentForge

**Group:** 10

**Date:** 27/11/2026

**Time:** 21:00-21:45

**Sprint:** Sprint 4 (PA4)

**Meeting type:** Sprint Review / Retrospective (joint session with Scrum 2)

**Location / Platform:** Google Meet

**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)

**Note taker:** Bế Trọng Cường

**Basis:** Attendance and meeting times were confirmed. Scrum 2 and Sprint Review shared the 27/11 session. The progress summary uses Sprint Planning, the Jira screenshot and Git history. The retrospective sections use the confirmed meeting outcome.

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 28/11/2026 | Bế Trọng Cường | docs: complete Sprint 4 weekly report (AF-89) |
| 1.1 | 28/11/2026 | Bế Trọng Cường | docs: address Sprint 4 report review (AF-89) |
| 1.2 | 28/11/2026 | Bế Trọng Cường | docs: complete Scrum actions and retrospective (AF-89) |
| 1.3 | 28/11/2026 | Bế Trọng Cường | docs: clarify sprint meeting dates and planned work (AF-89) |
| 1.4 | 28/11/2026 | Nguyễn Văn Toàn | docs: keep Sprint 4 minutes within the meeting dates (AF-89) |
| 1.5 | 28/11/2026 | Nguyễn Văn Toàn | docs: list the Sprint 4 review demonstrations (AF-89) |
| 1.6 | 28/11/2026 | Nguyễn Văn Toàn | docs: add scrum obstacles and Sprint 4 retrospective findings (AF-89) |

## Attendees
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Member | Name | Present |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Yes |
| M2 | Dương Văn Phước | Yes |
| M3 | Nguyễn Thế Phát | Yes |
| M4 | Nguyễn Minh Quân | Yes |
| M5 | Bế Trọng Cường | Yes |

## What Went Well
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Most of the assigned work met the sprint requirements. The sprint progress screenshot shows AF-75 to AF-82 Done. Git also records the AF-74 Spec Kit 008 merge in PR #96 on 25/11 and the AF-89 planning merge in PR #93 on 24/11. For AF-80, the implementation commit [5796234](https://github.com/nvtoan0201-swe/agentforge/commit/5796234) was recorded at 00:35 on 27 November and [PR #101](https://github.com/nvtoan0201-swe/agentforge/pull/101) merged at 09:41 that morning (UTC+7). The team demonstrated the 008 test chat and approval flow, the 009 Delivery page, the public chat page with the embeddable widget, and the agent package download.

## What Went Wrong
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The supplied screenshot lists AF-83 to AF-89 as In Review and AF-90 and AF-91 as To Do. The planned code freeze was noon on 26 November. The [AF-80 merge](https://github.com/nvtoan0201-swe/agentforge/pull/101) and the [AF-81 merge](https://github.com/nvtoan0201-swe/agentforge/pull/104) on 27 November took place after that target.

## What Problems and What Caused Them
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Two implementation tasks, AF-80 and AF-81, were merged after the code freeze. The sprint lasted only three days, and the plan made AF-79 and AF-81 depend on the AF-78 migration and models. Any delay in the shared foundation therefore moved the dependent tasks closer to the freeze, which left little time for review.

## What Can Be Done Differently in the Next Sprint
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Merge shared foundations such as migrations and models first, and review each pull request as soon as it is ready. Plan a buffer between the code freeze and the submission for diagram checks, the demo video and packaging.

## Lessons Learned
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Identifying the dependency order between tasks during Sprint Planning helps the team schedule dependent work and keep the code freeze realistic.

## Sprint 4 Jira Progress
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

![Sprint 4 Jira backlog](images/2026-11-26-sprint-review-jira-board.png)

*Figure 1: Sprint 4 task assignments and progress in Jira. AF-80 is marked Done.*
