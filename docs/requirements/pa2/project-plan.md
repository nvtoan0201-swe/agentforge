# AgentForge Project Plan

<!-- PA2-2026, part A. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the sign-off line directly under every heading. -->

## 1. Introduction

> Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-24 (M2). TODO: not written yet. -->

## 2. Project Overview

> Performed by: Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-24 (M2). TODO: not written yet. -->

## 3. Project Organization

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

<!-- AF-25 (M1). -->

### 3.1 Team Structure and Roles

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

The team has five members. Every member works full-stack, and the role of each member shows who leads that area. Each member has one backup, who takes over the work when the owner cannot continue.

| Member | Name | Role | Tech area | Backup |
|---|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Team Lead / Scrum Master | Architecture, DevOps | M4 |
| M2 | Dương Văn Phước | Product / Requirements | Backend (marketplace) | M5 |
| M3 | Nguyễn Thế Phát | UI/UX | Frontend | M2 |
| M4 | Nguyễn Minh Quân | AI / Technical | AI, agent runtime | M1 |
| M5 | Bế Trọng Cường | Documentation / QA | Testing | M3 |

M1 merges every pull request. Pull requests for M1's tasks are reviewed by M2. M5 proofreads documentation pull requests with comments.

### 3.2 Risk Management

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

The team has identified four risks. Each risk has a mitigation, and the owner of the risk reports it to M1 as soon as it is known.

| Risk | Mitigation |
|---|---|
| A member cannot finish a task on time. | The backup member from section 3.1 takes over the task, or M1 rebalances the workload at the next Scrum meeting and updates the due date in Jira. |
| A pull request is not reviewed before the course deadline. | Each member opens the pull request at least one day before the due date. M5 proofreads and M1 merges before the deadline. |
| The scope grows beyond the agreed features. | The scope is the eight functional groups and two AI features in the product scope. Ideas outside this scope are recorded as proposals and enter the documents only after M1 agrees. |
| A tool is unfamiliar to part of the team, such as Spec Kit, Mermaid or PDF export. | Each member completes the Spec Kit training task and submits evidence. The PDF export follows the process used for PA1. |

## 4. Project Plan

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

### 4.1 Process

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

The project follows Scrum. Each Project Assignment is one sprint, so the five PAs map to five sprints. Each sprint starts with Sprint Planning, has Scrum meetings during the sprint, and ends with Sprint Review. Each Jira task has one owner, a due date and a status that matches the real progress. Every task has one branch and one pull request, and each pull request is reviewed by another member.

### 4.2 Sprint 2 Tasks

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

Sprint 2 covers PA2. The table lists the tasks in Jira project AF. The due dates come from the onboarding guides. A due date marked TODO is not yet set in the team's sources.

| Jira key | Task | Owner | Due |
|---|---|---|---|
| AF-24 | Project Plan: introduction and project overview | M2 | 18/10 |
| AF-25 | Project Plan: project organization and risks | M1 | TODO |
| AF-26 | Project Plan: 5-sprint schedule and build plan | M1 | TODO |
| AF-27 | Initialize Spec Kit in `src/` and open PR | M1 | Done |
| AF-28 | Spec Kit constitution for AgentForge | M4 | 18/10 |
| AF-29 | Spec Kit training: M1 | M1 | TODO |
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
| AF-45 | Export git log, package PA2-Group zip and submit | M1 | TODO |
| AF-47 | Setup GitHub for PA2 | M1 | Done |
| AF-48 | Update onboarding guides and review rules | M1 | Done |

### 4.3 Schedule

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

Sprint 1 (PA1) ran from 10/10/2026 to 17/10/2026. Sprint 2 (PA2) runs from 17/10/2026 to 20/10/2026, with the Sprint 2 Planning meeting after the Sprint 1 Review on 16/10/2026. TODO: the dates for Sprints 3 to 5 (PA3 to PA5) are not in the repository. Each sprint is planned at 2 to 3 weeks, as the assignment suggests.

### 4.4 Build Plan

> Performed by: Nguyễn Văn Toàn | Reviewed by: Dương Văn Phước | Edited by: Nguyễn Văn Toàn

TODO: the number of builds for testing and the date of each build are not decided yet. The final sprint (PA5) includes a demo of all features, so the builds must be planned across the five sprints. M1 will decide this before the PA2 submission.
