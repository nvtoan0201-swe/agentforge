# Sprint Review - Sprint 1

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Project:** AgentForge
**Group:** 10
**Date:** 2026-10-16
**Sprint:** Sprint 1 (PA1)
**Meeting type:** Sprint Review
**Location / Platform:** Google Meet
**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)
**Note taker:** Bế Trọng Cường

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/10/2026 | Nguyễn Văn Toàn | docs: add member onboarding guides and M1 review rules (AF-1) |
| 1.1 | 16/10/2026 | Bế Trọng Cường | docs: add Sprint 1 review minutes (AF-21) |
| 1.2 | 16/10/2026 | Bế Trọng Cường | docs: revise review minutes per team feedback and update end board (AF-21) |
| 1.3 | 16/10/2026 | Bế Trọng Cường | docs: fix attendees and attribution formatting per M1 approval (AF-21) |
| 1.4 | 17/10/2026 | Nguyễn Văn Toàn | docs: complete PA1 deliverables and submission package (AF-23) |

## Attendees
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Member | Name | Present |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Yes |
| M2 | Dương Văn Phước | Yes |
| M3 | Nguyễn Thế Phát | Yes |
| M4 | Nguyễn Minh Quân | Yes |
| M5 | Bế Trọng Cường | Yes |

The course instructor joined as a guest for a project idea consultation during the review.

## What Went Well
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

All PA1 draft documents were completed and submitted for review by their due dates: the project proposal with the AI feature section, both app surveys with comparison and UI/UX patterns, the team contract, and the planning and scrum meeting minutes. The team followed the agreed workflow throughout the sprint: every task had exactly one assignee in Jira, each task went through one branch and one pull request, and no change was pushed directly to `main`. Both M1 review rounds caught real issues before merging (wrong assignees in the planning minutes, missing evidence in the scrum minutes), which shows the review process works. The team also received direct instructor feedback on the project idea before submission.

## What Went Wrong
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The AI coding account evidence tasks (AF-6–AF-10) missed the 12/10 due date and were only completed near the end of the sprint. Both M1 review rounds also caught mismatches between the minutes and the Jira board (wrong assignees in the planning minutes, missing evidence in the scrum minutes), which cost an extra correction round each time. During the instructor consultation, the early discussion showed the three sides' responsibilities (client, builder, platform owner) were still confusing until the walkthrough clarified them.

## What Problems and What Caused Them
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The team designed the hiring flow first without defining where the AI lives on the platform and who operates it, which is why the consultation spent time clarifying the client, builder, and platform owner responsibilities. A second unaddressed problem is customer-history sharing and privacy: the proposal covers uploading menus and price lists, but a useful client agent also needs each customer's visit history, and there is no defined mechanism for the business to share that history with the platform without leaking its database. These gaps come from treating knowledge as static documents instead of designing the data exchange between the client and the platform.

## What Can Be Done Differently in the Next Sprint
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The instructor recommended two directions: (a) build a plain freelancer site for safety, or (b) keep the AI Agent idea but drop the builder/dev role, so the client works directly with the platform owner who reuses one shared base AI for many clients. The team took the instructor's feedback into account but decided to keep the original plan, with the builder role and the eight functional groups, instead of switching to option (b). The next sprint must therefore define the customer-history sharing and privacy mechanism and spell out the AI responsibilities of the platform within the current proposal scope. It must also agree on the smallest set of functional groups that still demonstrates the full flow instead of covering all eight groups shallowly. On process, the team will capture Jira screenshots on meeting days instead of days later, and request M1 review earlier so assignee and evidence issues are caught sooner.

## Lessons Learned
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

First, scope must match what the team can actually deliver. The product direction lists 8 functional groups plus 2 AI features, which is more than the remaining sprints can build at a useful depth, so the next sprint should agree on the smallest set of groups that still demonstrates the full flow instead of covering everything shallowly.

Second, decide how the client's data is shared before building a knowledge-grounded feature. A client agent needs each customer's visit history, but the platform cannot ask the business to expose its whole database, so the sharing and privacy design must be agreed together with the feature rather than after it.

Third, Jira and GitHub must tell the same story. One task has one assignee, one branch and one pull request; the PR is reviewed before merge, the Jira status is updated when the PR is merged, and screenshots are taken during the meeting. The M1 reviews of the planning and scrum minutes caught exactly these mismatches.

## Jira Board Screenshot at Sprint End
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

![Jira board at the end of Sprint 1](images/2026-10-16-sprint-review-jira-board.png)

*Figure 1: Jira board at the end of Sprint 1 (16 Done, 2 In Review: AF-21 and AF-22, 1 To Do: AF-23 package and submit).*
