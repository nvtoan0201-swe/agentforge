# AgentForge Reflective Report

**Group 10 · PA5 · 24 December 2026**

## 1. Team Experience
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

We divided AgentForge into modules, but a client sees one workflow. When the client approves an agent, the builder should get paid and the exact version the client tested should go live. Working out how to verify all three results together taught us where we needed to coordinate across modules.

**What worked**

- **Walking through a real request clarified responsibilities.** In [Sprint 1](sprint-1/sprint-review.md), the instructor asked who would operate the agent. Describing the handoff from a business to a builder exposed a second question about access to customer history. We could explain how a shop would supply a menu, but we had no basis for promising access to its customer database. The walkthrough helped us distinguish the client who hires a builder from the visitor who later uses the agent.
- **Review caught mistakes that a checklist could miss.** In [Sprint 2](sprint-2/sprint-review.md), each Vision section had an owner and reviewer. Review of AF-41 found business rules repeated as quality attributes. Asking whether a requirement describes what a user can do or how well the system must do it gave us a practical way to separate those sections.
- **Testing from a second connection caught a timing bug.** In [Sprint 5, TC-005-16](../test/test-cases/005-proposals.md), we checked the escrow as soon as cancellation succeeded. On the earlier build, an independent reader still saw `HELD`. The ledger balanced by the next read. On 18 December we replayed the cases on `3919b0e` (18 of 19 passed) and ran them on `ec02ac0` (19 of 19 passed). The latter included [the fix that commits before responding](https://github.com/nvtoan0201-swe/agentforge/pull/132).

**What slowed us down**

- **Evidence was hard to reconstruct.** The [Sprint 2 board snapshot](sprint-2/sprint-review.md) taken on 21 October showed 14 cards in Done. By then, the team had merged the work for 21 Sprint 2 tasks. AF-42 also had to be rebuilt from members’ declarations after the first draft used placeholders and an earlier Git log. A snapshot taken later could not establish what the board showed at a meeting.
- **Reviews competed with packaging.** The [Sprint 3 review](sprint-3/sprint-review.md) records prototype merges on November 11–12 and report merges on November 14. The demo and packaging depended on earlier work. A merged report alone could not establish that the demo and package were complete.
- **Shared tables affected the schedule.** In [Sprint 4](sprint-4/sprint-review.md), hosted chat and package export depended on AF-78’s migration and models. We split [the shared tables and approval handler](https://github.com/nvtoan0201-swe/agentforge/pull/99) from [the Delivery controls](https://github.com/nvtoan0201-swe/agentforge/pull/107). This let others use the schema before the page was ready, but the widget and export still merged on 27 November, a day after the planned freeze.

## 2. Spec Kit Experience
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

We used [handwritten implementation guides](../onboarding/code/README.md) for 002–006. The committed [Spec Kit features](../../src/specs/) begin with 007 in PA3. Both approaches used the shared design and [project principles](../../src/.specify/memory/constitution.md). The earlier guides worked well for explaining a module to its owner. The extra planning step paid off most when several owners needed a precise agreement about interfaces and tests.

| Feature | What changed in our work | Where judgment was still needed |
|---|---|---|
| [007 Administration](../../src/specs/007-administration/tasks.md) | A shared setup phase preceded AF-55 through AF-58. The [research notes](../../src/specs/007-administration/research.md) identified a missing way to read project titles for reports. | Adding a title to every project read would impose extra work on unrelated callers. The team chose a bulk lookup for the reports that needed titles. |
| [008 Test chat and approval](../../src/specs/008-test-chat-approval/tasks.md) | AF-76 and AF-77 separated backend and frontend work. Task T003 made the 50-question limit testable by specifying two requests starting at count 49. | An ordinary 51st-question test would miss two concurrent requests consuming the last slot. The backend had to protect the limit even if the page disabled its input. |
| [009 Delivery and reviews](../../src/specs/009-delivery-reviews/tasks.md) | Four phases made deployment, hosted chat, widget and export dependencies visible. M4 [recorded five changes](sprint-4/ai-usage-report.md) after running `/speckit-analyze`. | The [R11 decision](../../src/specs/009-delivery-reviews/research.md) still required a design review. The board showed weekly figures and first-message previews that the API did not supply. M1 and M3 agreed on the placement of supported values in [PR #107](https://github.com/nvtoan0201-swe/agentforge/pull/107). |

The task list helped us spot edge cases early, but it could also fall behind the decisions we made. For example, T050 in the 009 checklist is still open even though R11 and the [UI guide](../analysis-and-design/ui-design/README.md#delivery-layout-af-78-r11) record the agreed layout. Next time we would update the affected task and its design reference in the same pull request.

## 3. AI Tools Usage
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Planning.** In [Sprint 3](sprint-3/ai-usage-report.md), M4 used Claude Code to break Administration into work for three developers. Comparing the proposed plan with the merged interfaces brought up two gaps in getting project titles and builder profiles. The useful part was seeing those assumptions together early enough to agree on shared setup.

**Implementation.** For AF-77, M3 used Google Antigravity to draft the test-chat page, query hooks, components and tests. M3 checked client and builder permissions, ran the frontend checks and compared a 1440-pixel screenshot with the design. M1 later helped align the decision buttons. Passing tests and a visual comparison answered different questions. The [Sprint 4 AI log](sprint-4/ai-usage-report.md) records both checks.

**Test design.** For AF-78, [M2 asked Gemini](sprint-4/ai-usage-report.md) how to check for duplicate deployments and unwanted version changes. We kept both test goals and changed the setup. A second click on Approve stops at the project state check. The [backend test](../../src/backend/tests/modules/delivery/test_project_approved.py) instead sends the approval event to the handler twice and checks that one deployment with the same public key remains. Gemini also suggested that the builder submit a newer version after approval. The project is closed at that point, so M2 proposed adding the newer version as test data. We learned to check whether the steps can actually reach the code we want to test.

## 4. SDLC Feedback
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Problem and evidence | Change we recommend | How to check it |
|---|---|---|
| PA5 asks for the Spec Kit workflow across the product. Our [earlier modules](../onboarding/pa5-common.md) already followed handwritten guides when we adopted it. | Publish the final artifact requirements with PA1. Have the team take one small feature from specification to a passing test before dividing implementation work. | At the first coding review, trace one requirement through its plan, task, test and pull request. Label any later reconstruction explicitly. |
| In [Sprint 2](sprint-2/sprint-review.md), the board still showed AF-41 in review after its merge. In Sprint 5 we had to [replay the 16 December build](../test/test-cases/005-proposals.md) because the original run record was missing. | At the end of Scrum, each owner checks their cards against merged PRs. The recorder captures the board during the meeting. Testers save the commit, date and result with each run. | At review, trace one Jira card to its PR and one test result to its build without asking the author for missing details. |
| In [Sprint 4](sprint-4/sprint-review.md), AF-79 and AF-81 needed the same deployment tables. Late integration left little time to check the complete flow. | Agree on the API response and shared fields at planning. Review the migration and seed data in a small first PR. Reserve the last review slot for integration and demo rehearsal. | Before merging the remaining UI work, ask a developer from a dependent module to run the migration on a clean database and load one seeded deployment. Record the result in the first PR. |

## 5. Individual Contributions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 5.1 M1 - Nguyễn Văn Toàn
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: _

As Team Lead and Scrum Master, I set up the repository, the contributor rules in `AGENTS.md` and the [team contract](team-contract.md), wrote the onboarding guide for each sprint, and reviewed and merged most of the team's pull requests. In PA4 I updated the architecture to match the merged delivery code (AF-82, AF-83), and in PA5 I designed and ran the test cases for 006 and 008 (AF-97, AF-100). Writing a guide before each sprint let members start without waiting for me, but a guide could not replace an early, small agreement on shared interfaces and tables. Being the single merger also made me a bottleneck near each deadline. Next time I would share review with a second member and record evidence such as board snapshots and test-run commits while the work happens, not afterwards.

### 5.2 M2 - Dương Văn Phước
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

I worked on the requirements for AgentForge and built the Delivery page in PA4 (AF-78). In PA5, I tested refunds when a client cancelled a project (AF-96). As soon as the API returned `CANCELLED`, I checked the escrow status through a second database connection and saw `HELD`. The same query returned `REFUNDED` just 100 ms later. I learned to run that independent check right after the API responds because I would have missed the bug if I had only checked the final balance.

### 5.3 M3 - Nguyễn Thế Phát
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

As the UI/UX and frontend member, I implemented the accounts and profiles module (002), the administration screens (AF-57, AF-58), the test chat and approval page (AF-77), and the public chat page with its embeddable widget (AF-80), alongside early UI/UX survey, vision, and prototype work (AF-18, AF-40, AF-41, AF-66). In PA5, I designed and executed 64 manual test cases across accounts, administration, and delivery (AF-94, AF-98, AF-101). Testing the widget and public chat in a real browser uncovered a bug that our unit tests missed: `App.tsx` wrapped `<RouterProvider>` in `<AuthProvider>`, so `/a/:publicKey` still called `POST /api/v1/auth/refresh` even though `PublicChatPage` was tested in isolation without `App` (AF-122). Moving `/a/:publicKey` into an `anonymous` route group outside `AuthProvider` with an `<App>`-level regression test resolved the issue, and all 64 cases passed in the final run. I learned that isolated component tests with mocked APIs cannot replace testing through the real app shell and browser, so next time I would add an `<App>`-level integration test and record accepted design-board deviations against `openapi.yaml` as soon as each screen is built.

### 5.4 M4 - Nguyễn Minh Quân
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

As the AI and technical member, I worked on the simulated wallet and escrow (004), the Spec Kit plans for 007 and 009 (AF-54, AF-75) and the public hosted chat (AF-79). In PA5 I was responsible for testing our two AI features (AF-95, AF-99) and for the final use cases (AF-105). The fake AI provider always returns a well-formed brief, so two bugs appeared only when we ran the same feature with a real model: a reply with a missing closing brace made the brief fail (AF-117), and one brief promised a mobile app with payments that our builders cannot deliver (AF-118). I learned that a passing test with a fake provider tells us our own code works, but says little about what a real model will send back. We fixed both bugs and all 35 cases passed in the final run on 22 December, but we had found them only on 21 December, after our planned code freeze, so next time I would run a few live cases as soon as an AI feature is merged.

### 5.5 M5 - Bế Trọng Cường
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

In Sprint 4, I prepared the meeting minutes (AF-89) and compiled the team’s AI usage report (AF-88). For PA5, I prepared the test plan (AF-93), which organized 155 planned test cases across eight functional groups and assigned responsibilities for running tests and recording defects. I learned that a test result is easier to verify when the tester records the commit, date, and actual outcome at the time of the run. In a future sprint, I would agree on a common format for recording test results before the team starts testing.
