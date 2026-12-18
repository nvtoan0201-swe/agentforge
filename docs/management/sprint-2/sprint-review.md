# Sprint Review - Sprint 2

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA2-2026
**Project:** AgentForge
**Group:** 10
**Date:** 19/10/2026, 21:00 – 21:45
**Sprint:** Sprint 2 (PA2), 17/10/2026 – 20/10/2026
**Meeting type:** Sprint Review
**Location / Platform:** Google Meet
**Facilitator:** Nguyễn Văn Toàn (Team Lead / Scrum Master)
**Note taker:** Bế Trọng Cường

<!-- Copy this file from docs/management/templates/sprint-review.md at the end of each sprint.
     Store the Jira screenshot in docs/management/sprint-2/images/. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 19/10/2026 | Bế Trọng Cường | docs: add Sprint 2 weekly report minutes and Jira screenshot placeholders (AF-43) |
| 1.1 | 21/10/2026 | Bế Trọng Cường | docs: fill Sprint 2 planning, scrum and review minutes (AF-43) |
| 1.2 | 21/10/2026 | Bế Trọng Cường | docs: align Sprint 2 planning date with the Project Plan schedule (AF-43) |
| 1.3 | 21/10/2026 | Bế Trọng Cường | docs: include AF-46 in the Sprint 2 task list and counts (AF-43) |
| 1.4 | 21/10/2026 | Bế Trọng Cường | docs: add Sprint 2 Jira board screenshots and reference them (AF-43) |
| 1.5 | 21/10/2026 | Bế Trọng Cường | docs: reconcile Sprint 2 minutes with the Jira board and the merge history (AF-43) |

## Attendees
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

| Member | Name | Present |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Yes |
| M2 | Dương Văn Phước | Yes |
| M3 | Nguyễn Thế Phát | Yes |
| M4 | Nguyễn Minh Quân | Yes |
| M5 | Bế Trọng Cường | Yes |

No guest joined this review.

## What Went Well
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Eighteen of the 25 Sprint 2 tasks were merged before the review. Every Vision Document section had one owner and one reviewer, and sections 1 to 4 and section 5.9 and 5.10 were complete and merged on time. Four of the five members completed the Microsoft Learn Spec Kit module and attached a screenshot, so AF-29, AF-31, AF-32 and AF-33 closed within two days; AF-30 (M2) was still open at the review and was completed on 20/10, after the review. The branch-review-merge workflow held for the whole sprint: no commit went directly to `main`, and M1's reviews caught real defects rather than cosmetic ones, for example the wrong file path and the missing attribution line in AF-34, and business rules repeated as quality attributes in AF-41. When the AF-34 branch fell behind `main`, the conflict in section 1 was resolved by merging `main` into the branch instead of rebasing, so no work was lost.

## What Went Wrong
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

AF-30 (Spec Kit training for M2) was due on 18/10 and was still open at the review, making it the only overdue task in the sprint. AF-38 and AF-41 were due on 19/10 but were merged on 20/10, after the review had already taken place. The AI Usage Report (AF-42) was first submitted with placeholder example values and cited a git log that only covered PA1, so M1 rejected the pull request and the report had to be rebuilt from the team declaration form. The Jira board was not captured during the planning meeting on 16/10, at the scrum on 19/10 or at the review, so those ceremonies can only show a snapshot taken on another day; only the 18/10 snapshot was taken on the day of its own meeting. The board was also not kept in sync with the pull requests: it shows 14 cards in Done while 21 Sprint 2 tasks had been merged by 20/10, and AF-41 was merged on 20/10 but is still In Review on the final board. The merge history in `main` is therefore the authoritative record of what was completed, not the board.

## What Problems and What Caused Them
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

The AI Usage Report failed because it was treated as a document to format rather than as a record to collect. The entries were drafted before anyone had written down what they actually used, the example values were never replaced, and the evidence did not match the claims. The Jira screenshot problem has the same root cause and is the same one M1 flagged in Sprint 1: the minutes were written first and the evidence was planned for later. AF-30 slipped because the Spec Kit module is a training task with no dependency on anyone else's work, so it was left until the end and then ran out of time. AF-38 and AF-41 were both owned by members who had already delivered their other tasks, which hid how much work was still outstanding until the last day.

## What Can Be Done Differently in the Next Sprint
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Evidence is collected at the moment of the event: the Jira screenshot is taken during the meeting, and each AI usage entry is written by the member on the same day instead of being reconstructed from memory at the end of the sprint. Training tasks such as AF-29 to AF-33 get a fixed slot on the first day of the sprint rather than being treated as fill-in work. Reports that depend on other people's input, such as AF-42 and AF-43, get an input deadline one day before the report deadline, and the report is opened as a draft pull request on the first day so the missing entries are visible. For documents with strict formatting, the template is attached to the task description so that the first draft is already in the right shape.

## Lessons Learned
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

Evidence cannot be produced after the fact. Both failures of this sprint were evidence failures, not content failures: placeholder values in the AI Usage Report and Jira screenshots taken days later. The fix is procedural, not technical, and costs a few seconds per ceremony.

Delegating a document to an AI tool does not remove the work of understanding it. The AI Usage Report is graded on honesty, so short prompts are acceptable when the task is well defined, while unverified output is not. The first version had to be discarded because it contained examples instead of records.

Every teammate's input needs a deadline that falls before the deliverable that consumes it. AF-42 and AF-43 were the last tasks open because they waited on other members. The report owner should set the collection deadline one day before the Jira due date and track it in the scrum meetings.

## Jira Board Screenshot at Sprint End
> Performed by: Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: Bế Trọng Cường

![Jira board at the end of Sprint 2](images/2026-10-21-jira-board.png)

*Figure 1: Jira board at the end of Sprint 2, captured on 21/10/2026: To Do 1, In Review 4, Done 14. The board was not updated after the merges of 19/10 and 20/10, so it shows 14 cards in Done while 21 Sprint 2 tasks had been merged by then; the merge history in `main` is the authoritative record of what was completed.*
