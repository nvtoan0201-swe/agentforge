# Sprint Review - Sprint 1

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Project:** AgentForge
**Group:** 10
**Date:** 16/10/2026
**Sprint:** Sprint 1 (PA1)
**Meeting type:** Sprint Review
**Location / Platform:** Google Meet
**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)
**Note taker:** Bế Trọng Cường

## Attendees

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Member | Name | Present |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Yes |
| M2 | Dương Văn Phước | Yes |
| M3 | Nguyễn Thế Phát | No |
| M4 | Nguyễn Minh Quân | Yes |
| M5 | Bế Trọng Cường | Yes |

The course instructor joined as a guest for a project idea consultation during the review.

## What Went Well

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

All PA1 draft documents were completed and submitted for review by their due dates: the project proposal with the AI feature section, both app surveys with comparison and UI/UX patterns, the team contract, and the planning and scrum meeting minutes. The team followed the agreed workflow throughout the sprint: every task had exactly one assignee in Jira, each task went through one branch and one pull request, and no change was pushed directly to `main`. Both M1 review rounds caught real issues before merging (wrong assignees in the planning minutes, missing evidence in the scrum minutes), which shows the review process works. The team also received direct instructor feedback on the project idea before submission.

## What Went Wrong

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The instructor's main finding is that the marketplace as currently designed is a freelancer job board with no AI on the platform itself. Client-builder coordination happens as plain chat and file exchange, which could take place off-platform, and the platform owner's AI role was never defined. During the consultation roleplay (spa owner, AI dev, platform owner), the team could not show any function on the platform that involves AI. The AI coding account evidence tasks (AF-6–AF-10) missed the 12/10 due date and were still In Review at the end of the sprint. Responsibilities of the three sides remained confusing: a builder who cannot code has no clear dev work, while the platform owner has no defined AI duties.

## What Problems and What Caused Them

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The root cause behind the design finding is that the team designed the hiring flow first without defining where the AI lives on the platform and who operates it. A second unaddressed problem is customer-history sharing and privacy: the proposal covers uploading menus and price lists, but a useful spa agent also needs each customer's visit history, and there is no defined mechanism for the spa to share that history with the platform without leaking its database. These gaps come from treating knowledge as static documents instead of designing the data exchange between the client and the platform.

## What Can Be Done Differently in the Next Sprint

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The instructor recommended two directions: (a) build a plain freelancer site for safety, or (b) keep the AI Agent idea but drop the builder/dev role, so the spa owner works directly with the platform owner who reuses one shared base AI for many clients. The team agreed after the review to follow the instructor's recommendation (option b), as confirmed by M1 in the team chat on 16/10. The next sprint must therefore define the customer-history sharing and privacy mechanism and spell out the platform owner's AI responsibilities in the revised proposal scope. On process, the team will capture Jira screenshots on meeting days instead of days later, and request M1 review earlier so assignee and evidence issues are caught sooner.

## Lessons Learned

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

First, validate where the AI lives and who operates it before designing marketplace flows; a hiring workflow alone is a freelancer site, not an AI project. Second, the project's core value is reused AI plus domain data exchange: one shared AI serving many clients is cheaper per client than one custom build each, and that logic should shape the scope. Third, privacy and data-sharing design must accompany any knowledge-grounded feature from the start. Fourth, evidence discipline matters: screenshots taken at meeting time and Jira assignees matching the minutes, because both M1 review rounds this sprint caught exactly these mismatches.

## Jira Board Screenshot at Sprint End

> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

![Jira board at the end of Sprint 1](images/2026-10-16-sprint-review-jira-board.png)

*Figure 1: Jira board at the end of Sprint 1 (12 Done, 6 In Review, 1 To Do: AF-23 package and submit).*
