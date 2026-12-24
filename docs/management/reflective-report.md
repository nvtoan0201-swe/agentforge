# AgentForge Reflective Report

**Group 10 · PA5 · 19 December 2026**

## 1. Team Experience
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

A client accepts a builder’s work, money changes hands and a hosted agent becomes available. Each of these steps had an owner. Our harder decisions came at the boundaries, where one person’s definition of “finished” became another person’s starting point.

**What worked**

- **Walking through a real request clarified responsibilities.** In [Sprint 1](sprint-1/sprint-review.md), the instructor asked who would operate the agent. Describing the handoff from a business to a builder exposed a second question about access to customer history. We could explain how a shop would supply a menu, but we had no basis for promising access to its customer database. The walkthrough helped us distinguish the client who hires a builder from the visitor who later uses the agent.
- **Review caught mistakes that a checklist could miss.** In [Sprint 2](sprint-2/sprint-review.md), each Vision section had an owner and reviewer. Review of AF-41 found business rules repeated as quality attributes. Asking whether a requirement describes what a user can do or how well the system must do it gave us a practical way to separate those sections.
- **Checking the same operation from two perspectives exposed a defect.** In [Sprint 5, TC-005-16](../test/test-cases/005-proposals.md), the cancellation response said `CANCELLED` while a second database connection still saw `HELD`. A read 100 ms later saw the full refund. Checking only the final balance would have missed this. On the December 18 replay of `3919b0e`, 18 of 19 cases passed. On `ec02ac0`, all 19 passed and the first read already showed `REFUNDED`. The [transaction fix](https://github.com/nvtoan0201-swe/agentforge/pull/132) was already in that build.

**What slowed us down**

- **Evidence was hard to reconstruct.** At the end of [Sprint 2](sprint-2/sprint-review.md), the captured board showed 14 tasks done, while Git recorded 21 merges by October 20. AF-42 also had to be rebuilt from members’ declarations after the first draft used placeholders and an earlier Git log. A snapshot taken later could not establish what the board showed at a meeting.
- **Reviews competed with packaging.** The [Sprint 3 review](sprint-3/sprint-review.md) records prototype merges on November 11–12 and report merges on November 14. The demo and packaging depended on earlier work. A merged report alone could not establish that the demo and package were complete.
- **Shared tables set the pace.** In [Sprint 4](sprint-4/sprint-review.md), hosted chat and package export needed AF-78’s migration and models. The team demonstrated the public widget and download, but AF-80 and AF-81 merged on November 27, after the planned November 26 noon freeze. Splitting the foundation from the Delivery controls let others start using the schema while the page was still under review.

## 2. Spec Kit Experience
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

We used [handwritten implementation guides](../onboarding/code/README.md) for 002–006. The committed [Spec Kit features](../../src/specs/) begin with 007 in PA3. Both approaches used the shared design and [project principles](../../src/.specify/memory/constitution.md). The earlier guides worked well for explaining a module to its owner. The extra planning step paid off most when several owners needed a precise agreement about interfaces and tests.

| Feature | What changed in our work | Where judgment was still needed |
|---|---|---|
| [007 Administration](../../src/specs/007-administration/tasks.md) | A shared setup phase preceded AF-55 through AF-58. The [research notes](../../src/specs/007-administration/research.md) identified a missing way to read project titles for reports. | Adding a title to every project read would impose extra work on unrelated callers. The team chose a bulk lookup for the reports that needed titles. |
| [008 Test chat and approval](../../src/specs/008-test-chat-approval/tasks.md) | AF-76 and AF-77 separated backend and frontend work. Task T003 made the 50-question limit testable by specifying two requests starting at count 49. | An ordinary 51st-question test would miss two concurrent requests consuming the last slot. The backend had to protect the limit even if the page disabled its input. |
| [009 Delivery and reviews](../../src/specs/009-delivery-reviews/tasks.md) | Four phases made deployment, hosted chat, widget and export dependencies visible. M4 [recorded five changes](sprint-4/ai-usage-report.md) after running `/speckit-analyze`. | The [R11 decision](../../src/specs/009-delivery-reviews/research.md) still required a design review. The board showed weekly figures and first-message previews that the API did not supply. M1 and M3 agreed on the placement of supported values in [PR #107](https://github.com/nvtoan0201-swe/agentforge/pull/107). |

The most useful output was a question we could settle before two people coded different answers. A generated task list also needed maintenance. For example, the 009 checklist still leaves T050 open while R11 records an agreed layout. To check what shipped, we had to follow the decision through to the implementation and its tests.

## 3. AI Tools Usage
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Planning.** In [Sprint 3](sprint-3/ai-usage-report.md), M4 used Claude Code to break Administration into work for three developers. Comparing the proposed plan with the merged interfaces brought up two gaps in getting project titles and builder profiles. The useful part was seeing those assumptions together early enough to agree on shared setup.

**Implementation.** For AF-77, M3 used Google Antigravity to draft the test-chat page, query hooks, components and tests. M3 checked client and builder permissions, ran the frontend checks and compared a 1440-pixel screenshot with the design. M1 later helped align the decision buttons. Passing tests and a visual comparison answered different questions. The [Sprint 4 AI log](sprint-4/ai-usage-report.md) records both checks.

**Test design.** Gemini suggested approving a project twice and having the builder create a newer version after approval. Neither action exercises the intended behavior through the normal workflow. A second approval stops at the project state check. To test duplicate delivery, the [backend test](../../src/backend/tests/modules/delivery/test_project_approved.py) replays the approval event and checks that the deployment keeps its public key. For the newer-version idea, [M2 proposed](sprint-4/ai-usage-report.md) a controlled fixture because the builder cannot submit again after approval. We learned to check whether a test can reach the condition it claims to exercise.

## 4. SDLC Feedback
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Problem and evidence | Change we recommend | How to check it |
|---|---|---|
| PA5 asks for the Spec Kit workflow across the product. Our [earlier modules](../onboarding/pa5-common.md) already followed handwritten guides when we adopted it. | Publish the final artifact requirements with PA1. Have the team take one small feature from specification to a passing test before dividing implementation work. | At the first coding review, trace one requirement through its plan, task, test and pull request. Label any later reconstruction explicitly. |
| A late board screenshot could not explain the gap between tasks and merges in [Sprint 2](sprint-2/sprint-review.md). The original December 16 run record for [005](../test/test-cases/005-proposals.md) was also unavailable. | Make evidence collection part of the activity. The meeting recorder saves the board before the meeting ends. The tester records the commit, date and actual result during each run. | At review, pick one task and one test. A reviewer should be able to reconstruct both without asking the author for a date. |
| [Sprint 4](sprint-4/sprint-review.md) left little room between changes to shared tables and the demo. | Split shared migrations and seed data into the first review of the sprint. Have a dependent developer run a clean migration and one representative request before starting the remaining UI work. | Record that check in the foundation PR and reserve the last review window for integration, rehearsal and packaging. |

## 5. Individual Contributions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 5.1 M1 - Nguyễn Văn Toàn
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: _

As Team Lead and Scrum Master, I set up the repository, the contributor rules in `AGENTS.md` and the [team contract](team-contract.md), wrote the onboarding guide for each sprint, and reviewed and merged most of the team's pull requests. In PA4 I updated the architecture to match the merged delivery code (AF-82, AF-83), and in PA5 I designed and ran the test cases for 006 and 008 (AF-97, AF-100). Writing a guide before each sprint let members start without waiting for me, but a guide could not replace an early, small agreement on shared interfaces and tables. Being the single merger also made me a bottleneck near each deadline. Next time I would share review with a second member and record evidence such as board snapshots and test-run commits while the work happens, not afterwards.

### 5.2 M2 - Dương Văn Phước
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: M2 to provide a personal reflection of 3–5 sentences on their contribution and what they learned.

### 5.3 M3 - Nguyễn Thế Phát
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

TODO: M3 to provide a personal reflection of 3–5 sentences on their contribution and what they learned.

### 5.4 M4 - Nguyễn Minh Quân
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

As the AI and technical member, I worked on the simulated wallet and escrow (004), the Spec Kit plans for 007 and 009 (AF-54, AF-75) and the public hosted chat (AF-79). In PA5 I was responsible for testing our two AI features (AF-95, AF-99) and for the final use cases (AF-105). The fake AI provider always returns a well-formed brief, so two bugs appeared only when we ran the same feature with a real model: a reply with a missing closing brace made the brief fail (AF-117), and one brief promised a mobile app with payments that our builders cannot deliver (AF-118). I learned that a passing test with a fake provider tells us our own code works, but says little about what a real model will send back. We fixed both bugs and all 35 cases passed in the final run on 22 December, but we had found them only on 21 December, after our planned code freeze, so next time I would run a few live cases as soon as an AI feature is merged.

### 5.5 M5 - Bế Trọng Cường
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

In Sprint 4, I prepared the meeting minutes (AF-89) and compiled the team’s AI usage report (AF-88). For PA5, I prepared the test plan (AF-93), which organized 155 planned test cases across eight functional groups and assigned responsibilities for running tests and recording defects. I learned that a test result is easier to verify when the tester records the commit, date, and actual outcome at the time of the run. In a future sprint, I would agree on a common format for recording test results before the team starts testing.
