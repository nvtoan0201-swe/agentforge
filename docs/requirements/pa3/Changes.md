# AgentForge PA3 Changes.md

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA3-2026

This document lists every change made to the PA2 Project Plan and Vision Document during the PA3 revision, one section per revised document. Each change states what the PA2 version said, what the PA3 version says, and why.

## Section A: Changes to the Project Plan
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

The PA2 Project Plan (`docs/requirements/pa2/project-plan.md`) was revised into the PA3 Project Plan (`docs/requirements/pa3/project-plan.md`) by AF-60. The changes below compare the PA3 file to the PA2 file section by section.

### A.1 Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Header comment.** The PA2 comment ("Initial draft. It is revised in PA3-2026 after TA feedback.") is replaced by a `Project Assignment: PA3-2026` line and a comment saying the file is revised from `docs/requirements/pa2/project-plan.md` and that every change is listed in this `Changes.md`.
- **Revision statement.** The closing sentence of the Introduction changed from "The initial PA2 plan will be revised in PA3 after teaching-assistant feedback." to a statement that this is the second version, revised in PA3. The team revised it **without waiting for TA feedback on PA2**; the revision records the real Sprint 2 and Sprint 3 dates and tasks, the work already built, the risks met in Sprint 3, and the updated plan for Sprints 4 and 5.
- **Sign-off.** The `Edited by` line now lists M2 - Dương Văn Phước **and** M1 - Nguyễn Văn Toàn.

### A.2 Project Overview
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Goals (2.1), Scope (2.2), Assumptions (2.4).** Content is unchanged from PA2.
- **Deliverables (2.3).** The PA2 paragraph that described PA2 deliverables and said "The plan and vision will be revised in PA3" is replaced by a per-assignment list of deliverables: what PA2 delivered, what PA3 delivers (this revised plan, the detailed Vision Document, `Changes.md`, the use-case diagrams, one use-case specification with UI prototype screenshots per use case, Administration implemented with Spec Kit, and a narrated video demo), what PA4 and PA5 will deliver, and the note that every submission contains the Markdown sources, PDFs and Git history. The `Edited by` line now also lists M1 - Nguyễn Văn Toàn.

### A.3 Project Organization
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Risk Management (3.2).** The introductory sentence changed from "The team has identified four risks." to a statement that the team keeps a list of risks, that the **first four were identified in PA2**, and that the **last four were met or found during Sprint 3** and are added in this revision.
- **Four new risks added:**
  1. A sprint is much shorter than planned (Sprint 3 lasted four days, 08/11–11/11/2026, instead of the two weeks planned in PA2, for 19 tasks).
  2. A functional group depends on services of other groups (Administration 007 depends on 002–006).
  3. Several members work on one module at the same time and their pull requests conflict (three members build 007 in parallel through four Jira tasks).
  4. The PA5 demo requires every feature to be built with Spec Kit, but 002–006 were built before PA3 without it (marked `TODO: M1 to confirm`).

### A.4 Project Plan (Process, Sprint Tasks, Schedule, Build Plan)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Process (4.1).** Each Jira task now also has **a reviewer and a start date** (not only owner, due date and status), and every pull request is reviewed by another member **before M1 merges it**. A new paragraph explains that, **from PA3 onwards, functional groups are implemented with the Spec Kit workflow** (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks` in `src/specs/<feature>/`), that the task list is split into phases matching the implementation Jira tasks, and that the design documents in `docs/analysis-and-design/` stay fixed during implementation.
- **Sprint Tasks (4.2).** The PA2 section "Sprint 2 Tasks" is renamed **"Sprint Tasks"** and now lists two tables: the unchanged Sprint 2 (PA2) table and a **new Sprint 3 (PA3) table** (AF-54 to AF-72) with owner, start date and due date, ordered by priority and keyed to the PA3 assignment sections.
- **Schedule (4.3).**
  - Sprint 2 is now **Closed** (was "Active").
  - Sprint 3 is corrected from the planned 24/10–07/11/2026 to the real **08/11–11/11/2026** (four days), status Active, submission on 11/11/2026.
  - Sprints 4 and 5 no longer show planned end dates; they show **`TODO: set when PA4/PA5 is released`** because the assignments give a duration but no deadline.
  - A new paragraph records that **between Sprint 2 and Sprint 3 (25/10–07/11/2026) the team built the platform foundation and features 002–006 without Spec Kit**, so that 007 could depend on them.
  - The per-sprint deliverable table is rewritten and gains a **"Before Sprint 3 (done)"** row listing the built features. The Sprint 3/4/5 descriptions are updated: Sprint 3 = revise the plan and vision, use-case diagrams and specs with UI prototypes, Spec Kit for 007 and its video, Build 2; Sprint 4 = C4 and deployment diagrams, Spec Kit for 008/009, Build 3; Sprint 5 = test plan/cases and bug report, release build, reflective report.
- **Build Plan (4.4).** A build is redefined as **a state of `main`** containing finished functional groups, tagged in GitHub and tested by a member who did not write the features; builds now run on the local Docker setup in `docs/analysis-and-design/dev-setup.md`. The PA2 note "Build 1 contains only Accounts & Profiles and Request Posting" is replaced by an explanation that, because 002–006 were built between Sprint 2 and Sprint 3, **Build 1 contains five functional groups** and later builds are renumbered. The build table gains a **Status** column and lists the actual merges/PRs that make up each build (Build 1 = foundation + 002–006, built, `TODO: tag build-1`; Build 2 = +007 on 11/11; Build 3 = +008/009; Release build = fixes).

## Section B: Changes to the Vision Document
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**Status: pending AF-59.** The PA3 revision of the Vision Document is owned by AF-59 ("Revise the Vision Document: requirements, alternatives and user environments", M2, due 09/11/2026). As of this writing, no `docs/requirements/pa3/vision-document.md` exists in the repository, so the PA3 changes cannot yet be compared to the PA2 Vision Document (`docs/requirements/pa2/vision-document.md`). The entries below record the planned scope of AF-59 and must be completed with the actual PA2 → PA3 differences once that file is merged.

### B.1 Introduction and References
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

TODO: Confirm whether Section 1 (Introduction, References) changes in PA3. The PA2 References table points to the PA2 sources; update it if a PA3 source (for example `docs/requirements/pa3/Changes.md`) is added.

### B.2 Positioning
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

TODO: List any change to Section 2 (Problem Statement, Product Position Statement) in PA3.

### B.3 Stakeholder and User Descriptions (Requirements, Alternatives, User Environments)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This is the main scope of AF-59. Planned revision areas, to be confirmed against the merged PA3 file:

- **3.3 User Environment:** update the environments and compatibility notes.
- **3.5 Alternatives and Competition:** update the comparison with the surveyed products.
- **Requirements:** update the stakeholder and user needs where they changed.

TODO: Replace this note with the actual PA2 → PA3 changes per subsection once `docs/requirements/pa3/vision-document.md` is merged.

### B.4 Product Overview
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

TODO: List any change to Section 4 (Product Perspective, Assumptions and Dependencies) in PA3.

### B.5 Product Features
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

TODO: List any change to Section 5 (eight functional groups, workflow diagrams, AI features) in PA3.

### B.6 Non-Functional Requirements
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

TODO: List any change to Section 6 (standards, performance, security, platform, quality attributes) in PA3.

<!--
NOTE: Section A is complete and matches the diff between docs/requirements/pa2/project-plan.md
and docs/requirements/pa3/project-plan.md (AF-60). Section B stays pending until AF-59 merges
docs/requirements/pa3/vision-document.md; do not invent changes before that file exists.
-->
