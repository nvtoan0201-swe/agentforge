# Team Contract

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Team:** AgentForge (M1-M5)
**Date:** 13/10/2026

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/10/2026 | Nguyễn Văn Toàn | chore: set up repository skeleton and documentation templates (AF-1) |
| 1.1 | 10/10/2026 | Nguyễn Văn Toàn | docs: add member onboarding guides and M1 review rules (AF-1) |
| 1.2 | 13/10/2026 | Nguyễn Văn Toàn | docs: add team contract (AF-12) |
| 1.3 | 13/10/2026 | Nguyễn Văn Toàn | docs: fill Edited by in team contract (AF-12) |
| 1.4 | 17/10/2026 | Nguyễn Văn Toàn | docs: complete PA1 deliverables and submission package (AF-23) |

## 1. Team Roles and Responsibilities
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

| Member | Name | Role | Primary responsibilities | Tech area | Backup |
|---|---|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Team Lead / Scrum Master | Lead sprint meetings, manage Jira and repo, merge and submit deliverables | Architecture, DevOps | M4 |
| M2 | Dương Văn Phước | Product / Requirements | Write proposal and use cases, own feature scope | Backend (marketplace) | M5 |
| M3 | Nguyễn Thế Phát | UI/UX | Lead app survey and UI design, define UI/UX patterns | Frontend | M2 |
| M4 | Nguyễn Minh Quân | AI / Technical | Design AI features, agent runtime, tech stack decisions | AI, agent runtime | M1 |
| M5 | Bế Trọng Cường | Documentation / QA | Doc standards, review all docs, PDF export, test plan | Testing | M3 |

All members work as full-stack engineers; roles define who leads each area. The backup takes over a member's responsibilities when that member is unavailable.

## 2. Communication Plan
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

The team uses one chat app for daily coordination, Google Meet for ceremonies, Jira for tasks and GitHub for code and documents. Every member checks the Messenger group chat regularly, at least once each working day.

| Channel | Purpose | Expected response time |
|---|---|---|
| Messenger group chat | Day-to-day coordination, quick questions, blockers, announcements | Within a few hours on weekdays; a genuinely urgent issue within 1 hour |
| Google Meet | Sprint Planning, Scrum and Sprint Review meetings | Join at the agreed time; if unavailable, notify the team in the chat in advance |
| Jira (project `AF`) | All tasks, assignee, status, start and due dates, task discussion | Move a task to In Progress or Done on the same day the work starts or ends |
| GitHub (pull requests) | Code and document changes, review and proofreading comments | Review requests answered within 24 hours, or a comment saying when they will be answered |

Escalation: anyone blocked for more than one day must report it to M1 in the group chat instead of waiting until the deadline. M1 escalates to the instructor or TA if the blocker is outside the team's control.

*(Communication protocols for decision-making and conflict resolution are in sections 6 and 7.)*

## 3. Work Schedule and Deadlines
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

Each Project Assignment (PA) is one Sprint. Sprint 1 (PA1) runs from 10/10/2026 to 17/10/2026 and includes one Sprint Planning meeting, two Scrum meetings and one Sprint Review meeting. Sprint 2 Planning follows the Sprint 1 Review.

| Date | Meeting |
|---|---|
| 10/10/2026 | Sprint 1 Planning |
| 12/10/2026 | Scrum meeting 1 |
| 15/10/2026 | Scrum meeting 2 |
| 16/10/2026 | Sprint 1 Review, followed by Sprint 2 Planning |

Internal deadlines, agreed so that review is possible before the course deadline:

- Every member opens a pull request at least one day before the task due date. For a task that starts and finishes on the same day, the pull request is opened that same day.
- M5 proofreads documentation pull requests and M1 reviews and merges them before the course deadline.
- All PA1 deliverables are exported to PDF and submitted by 17/10/2026.

Availability is agreed at Sprint Planning: members commit to the tasks and dates on the Jira board, and each member arranges their own working time around the fixed meeting schedule.

Contingency for delays: the task owner reports any risk to M1 as soon as it is known, at the latest one day before the due date. The backup member takes over the task or the team rebalances the workload at the next scrum, and M1 updates the due dates in Jira.

## 4. Code and Documentation Standards
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

The detailed rules live in `CONTRIBUTING.md`; this section summarizes the ones the team commits to.

Code:

- Every change goes through a branch and a pull request. `main` is protected and is never pushed to directly.
- Branch name is `<type>/AF-<id>-<short-desc>` using the types `feat`, `fix`, `docs`, `chore`, `test`; one Jira task per branch and per pull request.
- Commit messages follow Conventional Commits and end with the Jira key, e.g. `docs: add BotGigs survey (AF-12)`.
- Follow the existing style and patterns before adding new ones; keep functions small with descriptive names, handle errors explicitly, validate input on the server side, and leave no dead code or debug prints.
- Add or update tests for every feature or bug fix; run the existing tests before marking a task done and report the result honestly. Test plans, cases and reports go in `docs/test/`.

Documentation:

- All deliverables are written in **English** and **Markdown**, with diagrams in **Mermaid** wherever possible, and exported to PDF at submission.
- The first line after every `##` or `###` heading is the `Performed by / Reviewed by / Edited by` line, with `Reviewed by: Nguyễn Văn Toàn` always kept unchanged.
- Images are stored in the folder that matches their type, named in lowercase with hyphens and a numbered prefix when order matters, as PNG under 1 MB, and embedded with a relative path and a caption.

Review and secrets:

- M1 reviews and merges every pull request; M5 proofreads documentation pull requests through comments only, without approving or editing other members' content. Authors reply in the pull request after addressing comments.
- Never commit API keys, secrets, passwords or credentials; real values live in the gitignored `.env` and `.env.example` keeps variable names only. If a secret is committed by mistake, tell M1 immediately and rotate it.

## 5. Accountability and Performance
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

Contribution is tracked objectively through:

- **Jira:** every task has exactly one assignee, a start and a due date, and a status that reflects real progress. Tasks are not created, assigned and closed all at once after the work is done.
- **Git history:** commit messages carry the Jira key, so each member's work is visible in the log and in pull requests.
- **Documents:** the `Performed by` and `Edited by` lines record who wrote and edited each section, and M5's proofreading comments in pull requests show review activity.

Each member is expected to deliver the tasks they committed to, respond in the group chat within the agreed time, and attend the sprint meetings. Workload is reviewed at each Sprint Planning so that tasks are spread fairly (see the workload table in the Sprint 1 planning minutes).

Underperformance and late work:

1. If a task is at risk, the owner tells M1 in the group chat at least one day before the due date, and the reason is recorded at the next scrum.
2. M1 and the owner agree on a recovery plan: the backup member takes over the task, or the workload is rebalanced at the next scrum.
3. A missed deadline or unexcused absence from a meeting is noted in the scrum minutes and the member is reminded by M1.
4. If a member repeatedly misses tasks or meetings without notice and does not improve, M1 raises it with the instructor or TA; the Jira board, git history and minutes provide the evidence.

## 6. Decision-Making Process
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

- **Area decisions.** The lead of an area decides on details inside that area, as long as they do not change the agreed scope, schedule, tech stack or a deliverable. For example, M3 decides UI/UX patterns, M4 decides AI and technical implementation details, M5 decides documentation formatting, and M2 owns feature scope.
- **Team decisions.** Changes to scope, the schedule, the tech stack or a shared deliverable need the whole team. They are discussed in a sprint meeting and decided by **consensus** where possible.
- **Voting.** If consensus is not reached, the team takes a simple majority vote of the members present, with the Team Lead breaking a tie. M1 has the final say on process and workflow decisions.
- **Recording.** All decisions and who made them are written in the relevant meeting minutes (Sprint Planning, Scrum or Sprint Review) and reflected as tasks or status changes in Jira. Decisions are not final until recorded.

## 7. Conflict Resolution
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

Disagreements are handled openly and at the lowest level first, and always focus on the work, not the person:

1. **Direct discussion.** The members involved talk it over privately and in a respectful way, aiming to resolve it within one day.
2. **Mediation by the area lead.** If the members cannot agree, the lead of the relevant area helps mediate.
3. **Mediation by M1.** If it is still unresolved, M1 hears both sides and proposes a solution, which the team discusses.
4. **Team decision.** If needed, the team decides using the voting rule in section 6, and the outcome is recorded in the minutes.
5. **Instructor / TA.** As a last resort, M1 contacts the instructor or TA for guidance.

Any decision or change that comes out of a conflict is recorded in the minutes like any other decision.

## 8. Review and Update Process
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

- This contract is reviewed at the end of each Sprint, during the Sprint Review meeting. The team checks whether it still matches how the team actually works.
- Changes are proposed as a pull request to this file, with a Jira task for the change, and are approved by M1 and agreed by the whole team before being merged. M5 proofreads the wording.
- Minor clarifications may be made at any time through the same pull request process.
- After any change, all members re-sign the updated contract, and the new date is recorded at the top of the document.

## Signatures
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn

By signing, each member agrees to follow this contract.

| Member | Name | Signature | Date |
|---|---|---|---|
| M1 | Nguyễn Văn Toàn | Toàn | 17/10/2026 |
| M2 | Dương Văn Phước | Phước | 17/10/2026 |
| M3 | Nguyễn Thế Phát | Phát | 17/10/2026 |
| M4 | Nguyễn Minh Quân | Quân | 17/10/2026 |
| M5 | Bế Trọng Cường | Cường | 17/10/2026 |
