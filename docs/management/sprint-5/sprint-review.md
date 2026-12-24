# Sprint 5 Review and Retrospective

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project assignment:** PA5-2026  
**Project:** AgentForge  
**Group:** 10  
**Date:** 19 December 2026, 21:00 (Vietnam time)  
**Sprint:** Sprint 5 (PA5)  
**Meeting type:** Sprint Review and Retrospective  
**Location / Platform:** Google Meet  
**Facilitator:** M1 - Nguyễn Văn Toàn (Team Lead)  
**Report owner:** M5 - Bế Trọng Cường

This report records attendance and summarizes sprint-end results from GitHub and test records through 19 December (Vietnam time).

## Revision History
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

| Version | Date | Description |
|---|---|---|
| 0.1 | 23 December 2026 | AF-109 draft based on the available sprint-end evidence. |
| 0.2 | 24 December 2026 | Confirmed attendance and checked the sprint-end and follow-up dates. |
| 0.3 | 24 December 2026 | Added the evidence-based conclusion for the 19 December Review. |
| 0.4 | 24 December 2026 | Added the source and verification date to the backlog image caption. |
| 0.5 | 24 December 2026 | Removed the backlog illustration and retained the sprint review status table. |
| 0.6 | 24 December 2026 | Added Jira issue history for AF-96 as evidence for the sprint review status table. |
| 0.7 | 24 December 2026 | Recorded the missing 002, 007 and 009 execution results at sprint end and their 24 December follow-up. |

## Attendees
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Member | Name | Attendance |
|---|---|---|
| M1 | Nguyễn Văn Toàn | Present |
| M2 | Dương Văn Phước | Present |
| M3 | Nguyễn Thế Phát | Present |
| M4 | Nguyễn Minh Quân | Present |
| M5 | Bế Trọng Cường | Present |

## What Went Well
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

- Separate case-design and execution PRs made it possible to review steps and expected results before reviewing the results. Agent version submission and approval both had design and Run 1 changes merged by 17 December. [PR #125][125], [PR #126][126], [PR #129][129], [PR #130][130]
- The project recorded fixes for the mobile tab overflow (AF-112), the request transaction timing (AF-113) and the offline AI-brief error path (AF-114) during the sprint. The proposal and escrow results linked the refund finding AF-115 to its verification. [PR #131][131], [PR #132][132], [PR #135][135], [PR #139][139]
- The demo script and final architecture baseline were available on `main` on 17 December. [PR #127][127], [PR #128][128]

## What Went Wrong
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

- The plan called for AF-93 to merge by 15 December. Its PR opened on 19 December. The AF-94 accounts design and AF-96 proposal and escrow results merged on 19 December, after the planned 18 December results milestone. The AF-96 test record dates both the replay and final checks to 18 December. [PA5 schedule][plan], [PR #136][136], [PR #139][139], [PR #140][140]
- The AF-96 Run 1 result came from a replay of the 16 December code snapshot. The original Run 1 record was unavailable. For AF-95 and AF-99, the GitHub record through 19 December contained fake-mode Run 1 results. The live-AI final-run PRs were still outstanding. [Proposal and escrow results][proposals], [AI brief Run 1][133], [RAG test-chat Run 1][134]
- Jira showed AF-98 and AF-101 as Done at the Review, but the 002 Accounts, 007 Administration and 009 Delivery case files on `main` had no Run 1 or Final results. All 64 of their cases were still blank. [19 December repository snapshot][snapshot]

## What Problems and What Caused Them
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Problem | Cause shown by the evidence |
|---|---|
| Project section tabs overflowed on a 390 px viewport (AF-112). | The tabs could extend beyond the mobile viewport. The fix changed how they fit within the page. [PR #131][131] |
| The first read after cancellation could show a held balance even when the response had arrived (AF-115). | The response could precede the transaction commit. The change for AF-113 moved the commit before the response, and TC-005-16 verified the refund against a fresh read. [PR #132][132], [Proposal and escrow results][proposals] |
| An offline AI-brief request waited silently (AF-114). | Offline browser mutations were paused until connectivity returned. The fix made the request fail promptly so the UI could show its error. [PR #135][135] |
| Test-plan submission and some case evidence arrived after planned milestones. | The PR dates show when the records reached review or merged. The team has yet to confirm the reasons for the delays. [PA5 schedule][plan], [PR #136][136], [PR #139][139], [PR #140][140] |

## What Can Be Done Differently in the Next Sprint
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

- Give the test-plan review and the first case-design reviews their own checkpoints. Record any workstream still waiting for review at the next Scrum.
- Save the commit, run date, AI mode and evidence with each run. Label a later replay with its actual execution date and the revision replayed.
- Keep a regression check for the mobile viewport, the first read after a wallet mutation and the offline error path.
- Record the Jira board and attendance while each meeting is in progress.

## Lessons Learned
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

- A successful mutation response is only one part of a wallet check. Reading the ledger immediately afterward can reveal a transaction-timing defect.
- Fake-mode AI coverage helps verify application behavior. Live runs add evidence about actual model responses against the case criteria.
- Dated run records make it possible to reconstruct which cases ran, against which revision and whether a fix was verified.

## Sprint-End Progress
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Area | Evidence by the end of 19 December |
|---|---|
| PA5 onboarding (AF-92) | The sprint plan and onboarding guides merged on 14 December. [PR #116][116] |
| Proposal and escrow testing (AF-96) | The replay and final checks took place on 18 December. The design and results merged on 19 December at 15:37 and 15:38. [PR #138][138], [PR #139][139], [test record][proposals] |
| Architecture and design (AF-106) | Architecture and API updates merged on 17 December at 13:53. [PR #128][128] |
| Other test work | AF-97 and AF-100 Run 1 results merged on 17 December. The AF-95 and AF-99 fake-mode results merged on 18 December. The AF-94 account test design merged on 19 December. [PR #129][129], [PR #130][130], [PR #133][133], [PR #134][134], [PR #136][136] |
| Test plan and fixes | AF-93 and AF-116 had open PRs on 19 December. AF-112, AF-113 and AF-114 had merged fixes. [PR #140][140], [PR #141][141], [PR #131][131], [PR #132][132], [PR #135][135] |
| Demo and submission | The demo script merged on 17 December. The sprint-end records cover the script. They do not confirm rehearsal or submission. [PR #127][127] |

## Review Conclusion
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

The original PA5 plan scheduled submission for the evening of 19 December. At the Sprint Review, the team lead described progress as steady and confirmed 25 December 2026 as the revised planned submission date.

By the end of 19 December, the PA5 onboarding (AF-92), proposal and escrow test results (AF-96), and architecture and API baseline (AF-106) were on `main`. The demo script and fixes for the mobile layout, request transaction timing and offline AI brief were also on `main`. [PR #116][116], [PR #139][139], [PR #128][128], [PR #127][127], [PR #131][131], [PR #132][132], [PR #135][135]

PA5 validation was still open in the sprint-end record. The AF-93 test plan and AF-116 display-name fix were awaiting merge. The live-AI final-run results for AF-95 and AF-99 and the consolidated AF-102 test report were still outstanding on `main`. The 002 Accounts, 007 Administration and 009 Delivery case files had no recorded Run 1 or Final results, although Jira showed AF-98 and AF-101 as Done. The remaining testing work was to record the live runs and the 002, 007 and 009 results, then consolidate the final results and verified defects. [PR #140][140], [PR #141][141], [PR #149][149], [PR #150][150], [19 December repository snapshot][snapshot]

The AF-96 replay showed why each run needs a dated record of the tested revision and results. Record that information with the AI mode and affected defects where applicable, and distinguish the original run from later replays. [Proposal and escrow results][proposals]

## Post-Sprint Follow-up
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường, M1 - Nguyễn Văn Toàn

The AF-93 test plan and AF-116 fix merged on 20 December. AF-106 received a change-report update with the final commit reference on 22 December. The AF-95 and AF-99 live-AI final-run PRs merged on 23 December. [PR #140][140], [PR #141][141], [PR #148][148], [PR #149][149], [PR #150][150]

On 24 December, M3 recorded the Run 1 and Final results for 009 Delivery and 002 Accounts after the AF-122 public chat fix merged. The 007 Administration results were still in review. [PR #156][156], [PR #157][157], [PR #158][158], [PR #159][159]

## Jira Status at Sprint Review
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Jira issue history for AF-92 through AF-111 at 21:00 on 19 December (Vietnam time).

| Status | Jira issues |
|---|---|
| Done | AF-92, AF-96, AF-97, AF-98, AF-100, AF-101, AF-106 |
| In Review | AF-93, AF-107 |
| To Do | AF-94, AF-95, AF-99, AF-102, AF-103, AF-104, AF-105, AF-108, AF-109, AF-110, AF-111 |

![Jira issue history for AF-96](images/2026-12-19-review-af-96-history.png)

*Sprint Review, 19 December 2026. The screenshot shows the Jira issue history for [AF-96](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-96) after the meeting. AF-96 moved to Done at 15:38, before the Review at 21:00.*

[snapshot]: https://github.com/nvtoan0201-swe/agentforge/tree/4d5b549/docs/test
[plan]: https://github.com/nvtoan0201-swe/agentforge/blob/c74a56e/docs/onboarding/pa5-common.md
[proposals]: https://github.com/nvtoan0201-swe/agentforge/blob/4d5b549/docs/test/test-cases/005-proposals.md
[116]: https://github.com/nvtoan0201-swe/agentforge/pull/116
[125]: https://github.com/nvtoan0201-swe/agentforge/pull/125
[126]: https://github.com/nvtoan0201-swe/agentforge/pull/126
[127]: https://github.com/nvtoan0201-swe/agentforge/pull/127
[128]: https://github.com/nvtoan0201-swe/agentforge/pull/128
[129]: https://github.com/nvtoan0201-swe/agentforge/pull/129
[130]: https://github.com/nvtoan0201-swe/agentforge/pull/130
[131]: https://github.com/nvtoan0201-swe/agentforge/pull/131
[132]: https://github.com/nvtoan0201-swe/agentforge/pull/132
[133]: https://github.com/nvtoan0201-swe/agentforge/pull/133
[134]: https://github.com/nvtoan0201-swe/agentforge/pull/134
[135]: https://github.com/nvtoan0201-swe/agentforge/pull/135
[136]: https://github.com/nvtoan0201-swe/agentforge/pull/136
[138]: https://github.com/nvtoan0201-swe/agentforge/pull/138
[139]: https://github.com/nvtoan0201-swe/agentforge/pull/139
[140]: https://github.com/nvtoan0201-swe/agentforge/pull/140
[141]: https://github.com/nvtoan0201-swe/agentforge/pull/141
[148]: https://github.com/nvtoan0201-swe/agentforge/pull/148
[149]: https://github.com/nvtoan0201-swe/agentforge/pull/149
[150]: https://github.com/nvtoan0201-swe/agentforge/pull/150
[156]: https://github.com/nvtoan0201-swe/agentforge/pull/156
[157]: https://github.com/nvtoan0201-swe/agentforge/pull/157
[158]: https://github.com/nvtoan0201-swe/agentforge/pull/158
[159]: https://github.com/nvtoan0201-swe/agentforge/pull/159
