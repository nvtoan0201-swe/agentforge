# AgentForge Project Plan

**Project Assignment:** PA3-2026 (second submission of the Project Plan, part A)

<!-- PA3-2026, part A. Revised from docs/requirements/pa2/project-plan.md. Every change is listed in
docs/requirements/pa3/Changes.md. Write in English, in Markdown. Put the sign-off line directly under every heading. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 17/10/2026 | Nguyễn Văn Toàn | docs: write project organization and risks for PA2 (AF-25) |
| 1.1 | 17/10/2026 | Nguyễn Văn Toàn | docs: write 5-sprint schedule and build plan for PA2 (AF-26) |
| 1.2 | 18/10/2026 | Dương Văn Phước | docs: write two-role project plan overview (AF-24) |
| 1.3 | 18/10/2026 | Dương Văn Phước | docs: restore marketplace project scope (AF-24) |
| 1.4 | 23/10/2026 | Nguyễn Văn Toàn | docs: run approved agents on the platform in the PA2 Vision and Project Plan |
| 1.5 | 09/11/2026 | Nguyễn Văn Toàn | docs: copy project plan from PA2 for PA3 revision (AF-60) |
| 1.6 | 09/11/2026 | Nguyễn Văn Toàn | docs: revise project plan schedule, tasks, risks and builds for PA3 (AF-60) |
| 1.7 | 14/11/2026 | Bế Trọng Cường | docs: align Sprint 3 dates and progress with records (AF-71) |

## 1. Introduction
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

AgentForge is a web marketplace where clients hire builders to create custom text-based AI agents. The application has three user roles: Client, Builder and Admin. Clients describe their needs, compare proposals, select a builder and evaluate the submitted agent. Builders configure, revise and deliver agents through no-code forms, while administrators supervise builder access, templates, reports and simulated transactions.

This Project Plan provides a shared basis for planning and monitoring the team's work during the CS300 course. It defines the project goals, scope, deliverables and assumptions, followed by the team organization, risks, sprint schedule and build plan. This is the second version of the plan, revised in PA3. The team revised it without waiting for teaching-assistant feedback on PA2: the revision records the real Sprint 2 and Sprint 3 dates and tasks, the work already built, the risks met in Sprint 3 and the updated plan for Sprints 4 and 5.

## 2. Project Overview
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

<!-- AF-24. Sources: the product scope in docs/onboarding/README.md;
     PA1 proposal Sections 1 and 2; PA2 assignment Section A. -->

### 2.1 Goals
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

1. Help clients turn a business need into an editable, structured project brief through AI-assisted follow-up questions.
2. Enable builders to configure and revise agents using standard forms, reusable skills, a personal skill library and versioned JSON configurations.
3. Connect requirements, builder selection, client testing, approval, simulated payment release and hosting of the approved agent in one visible workflow.

### 2.2 Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients publish a project brief, compare proposals and select a builder, which places the agreed amount on hold in a simulated platform wallet. The builder configures the agent and submits a version for the client to test. The client approves it or requests changes; approval releases the held payment and puts the agent online on the platform, where the client shares it with their customers through a public chat link or a website widget. The client can also download the agent and run it independently. Administrators oversee the marketplace and handle reports involving held funds.

The scope consists of the eight functional groups defined in the team's product direction:

| Functional group | Planned behavior |
|---|---|
| Accounts & Profiles | Users register, sign in and select a role. Builders maintain profiles with skills, projects and ratings, and require administrator approval before participating. |
| AI-assisted Request Posting | Clients describe a need, answer follow-up questions, review and edit the generated brief, set a budget and deadline, and publish the request. |
| Proposals & Builder Selection | Builders browse and filter requests and submit proposals with quoted prices. Clients compare proposals and builder profiles before selecting a builder. |
| Agent Configuration (no-code) | Builders choose templates and configure instructions, sample answers, documents, handoff rules and API actions with mock responses. Skills have a name, when-to-use conditions and their own instructions, documents and actions; builders save them in a personal library. Each submitted JSON configuration creates a new version. |
| Test Chat & Approval | Clients test the latest submitted version within a message limit, approve it or request up to two revisions, and provide feedback through project notes. |
| Wallet & Escrow (simulated) | Demo top-ups fund simulated wallets. Selecting a builder holds the agreed payment; client approval transfers 90% to the builder and records 10% as the platform fee. Cancellation before submission refunds the held amount, and transaction history records the movements. |
| Delivery & Reviews | Approved agents are hosted on the platform. Clients share them through a public chat link or a one-line website widget without coding, and each answer is charged to the client's simulated wallet. Clients can pause the agent, set a daily message limit and read visitor conversations, or download the agent package and run it with their own API key. Clients and builders can exchange star ratings and written reviews. |
| Administration | Administrators approve or block builders, manage templates, handle violation reports, decide how held funds are handled when resolving reports, and inspect transaction records. |

The two AI features are **AI brief generation**, which produces goals, required documents, sample questions and scope after two or three follow-up questions, and **knowledge-grounded test chat (RAG)**, which selects a relevant skill, retrieves client documents and can trigger configured handoff rules or API actions.

**Out of scope.** Real payment gateways, builder-supplied custom code plugins, real-time chat, custom source-code export, a store of ready-made agents and model fine-tuning are outside the project scope. Hosted agents run on the team's demo deployment with simulated usage charges, not as a production service with real billing. The downloadable standard runner supports client-side use of the configuration.

### 2.3 Deliverables
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

The intended software deliverables are the AgentForge web application, including hosted approved agents with their public chat page and website widget, and approved agent ZIP packages for optional client-side use. Each package contains `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`; the client supplies their own AI provider API key.

Each Project Assignment adds documents and software. PA2 delivered the initial Project Plan and Vision Document, the Spec Kit initialization artifacts, training evidence, the AI Usage Report and the sprint meeting reports. PA3 delivers this revised plan, the detailed Vision Document, a `Changes.md` file listing the changes to both, the use-case diagrams and one use-case specification with UI prototype screenshots for every use case, the Administration functional group implemented with Spec Kit and a narrated video demo of it. PA4 delivers the revised use-case specifications, the C4 and deployment diagrams and two more functional groups implemented with Spec Kit. PA5 delivers the test plan and test cases with the bug report, the final product demo and the reflective report. Every submission contains the Markdown sources, the exported PDFs and the Git history. Build dates and the detailed schedule belong to Section 4.

### 2.4 Assumptions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

1. Payments use simulated balances, with no connection to a real payment gateway.
2. Hosted agents use the platform's AI provider key within daily limits. Clients who choose to self-host have a suitable local runtime environment and their own AI provider API key to operate the downloaded agent package.
3. The MVP supports text-based agents configured for individual clients.

## 3. Project Organization
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

<!-- AF-25 (M1). -->

### 3.1 Team Structure and Roles
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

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
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The team keeps a list of risks. Each risk has a mitigation, and the owner of the risk reports it to M1 as soon as it is known. The first four risks were identified in PA2. The last four were met or found during Sprint 3 and are added in this revision.

| Risk | Mitigation |
|---|---|
| A member cannot finish a task on time. | The backup member from section 3.1 takes over the task, or M1 rebalances the workload at the next Scrum meeting and updates the due date in Jira. |
| A pull request is not reviewed before the course deadline. | Each member opens the pull request at least one day before the due date. M5 proofreads and M1 merges before the deadline. |
| The scope grows beyond the agreed features. | The scope is the eight functional groups and two AI features in the product scope. Ideas outside this scope are recorded as proposals and enter the documents only after M1 agrees. |
| A tool is unfamiliar to part of the team, such as Spec Kit, Mermaid or PDF export. | Each member completes the Spec Kit training task and submits evidence. The PDF export follows the process used for PA1. |
| A sprint is much shorter than planned. The Jira schedule allocated four days (08/11 to 11/11/2026) for 19 Sprint 3 tasks. | Sprint Planning orders the tasks by priority and sets a merge deadline for each day (Spec Kit artifacts first, then code and specifications, then prototypes, video and packaging). Every pull request is opened as soon as its task is ready. |
| A functional group depends on services of other groups. Administration (007) calls the services of Accounts, Proposals, Wallet and Agent Configuration (002 to 006). | Features 002 to 006 were merged before Sprint 3 started, so 007 only calls their existing interfaces. If 007 cannot be finished, the fallback for the PA3 demo is Wallet & Escrow (004). |
| Several members work on one module at the same time and their pull requests conflict. Three members build 007 in parallel through four Jira tasks. | The Spec Kit task list gives each Jira task its own files. Shared changes (router registration, interface additions) go first in one small setup pull request, and the frontend works against the API mock until the backend is merged. |
| The PA5 demo requires every feature to be built with the Spec Kit workflow, but features 002 to 006 were implemented before PA3 without Spec Kit. | TODO: M1 to confirm. Proposed: in Sprint 5, generate Spec Kit specification, plan and task artifacts for 002 to 006 from the design documents and the merged code, and use them for the test review. |

## 4. Project Plan
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

### 4.1 Process
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The project follows Scrum. Each Project Assignment is one sprint, so the five PAs map to five sprints. Each sprint starts with Sprint Planning, has Scrum meetings during the sprint, and ends with Sprint Review. Each Jira task has one owner, a reviewer, a start date, a due date and a status that matches the real progress. Every task has one branch and one pull request, and each pull request is reviewed by another member before M1 merges it.

From PA3 onwards, functional groups are implemented with the Spec Kit workflow. One member writes the specification, plan and task list of a group (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks`) in `src/specs/<feature>/`, and that work is merged first. The task list is split into phases that match the implementation Jira tasks, so that several members can run `/speckit-implement` on their own phase in parallel. The design documents in `docs/analysis-and-design/` (architecture, modules, data model, API contract, state machines) stay fixed during implementation; a change to them needs its own pull request.

### 4.2 Sprint Tasks
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The tables list the tasks of Sprint 2 and Sprint 3 in Jira project AF. The due dates match the due dates on the Jira board.

**Sprint 2 (PA2)**

| Jira key | Task | Owner | Due |
|---|---|---|---|
| AF-24 | Project Plan: introduction and project overview | M2 | 18/10 |
| AF-25 | Project Plan: project organization and risks | M1 | 18/10 |
| AF-26 | Project Plan: 5-sprint schedule and build plan | M1 | 18/10 |
| AF-27 | Initialize Spec Kit in `src/` and open PR | M1 | 18/10 |
| AF-28 | Spec Kit constitution for AgentForge | M4 | 18/10 |
| AF-29 | Spec Kit training: M1 | M1 | 18/10 |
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
| AF-45 | Export git log, package PA2-Group zip and submit | M1 | 20/10 |
| AF-47 | Setup GitHub for PA2 | M1 | 17/10 |
| AF-48 | Update onboarding guides and review rules | M1 | 17/10 |

**Sprint 3 (PA3)**

The tasks come from the Sprint 3 Planning meeting (`docs/management/sprint-3/sprint-planning.md`), in priority order. The letter in brackets is the section of the PA3 assignment.

| Jira key | Task | Owner | Start | Due |
|---|---|---|---|---|
| AF-54 | Spec Kit for 007: specify, plan and tasks artifacts in `src/specs/007-administration` (E) | M4 | 08/11 | 09/11 |
| AF-55 | 007 backend: `violation_reports` migration and user/builder admin endpoints (E) | M2 | 08/11 | 10/11 |
| AF-56 | 007 backend: reports, resolve and transactions endpoints (E) | M1 | 08/11 | 10/11 |
| AF-57 | 007 frontend: `/admin/builders`, `/admin/users`, `/admin/transactions` (E) | M3 | 08/11 | 10/11 |
| AF-58 | 007 frontend: `/admin/reports`, `/projects/:id/report`, `/admin/templates` (E) | M3 | 09/11 | 10/11 |
| AF-59 | Revise the Vision Document: requirements, alternatives and user environments (B) | M2 | 08/11 | 09/11 |
| AF-60 | Revise the Project Plan and update the schedule (A) | M1 | 08/11 | 09/11 |
| AF-61 | Write `docs/requirements/pa3/Changes.md` from the A and B revisions (A, B) | M5 | 09/11 | 10/11 |
| AF-62 | Use-case diagrams in Mermaid covering every functional requirement of the Vision Document (C) | M2 | 08/11 | 09/11 |
| AF-63 | Use-case specifications for 002 Accounts and 003 Requests (D) | M2 | 09/11 | 10/11 |
| AF-64 | Use-case specifications for 004 Wallet, 005 Proposals and 007 Administration (D) | M5 | 08/11 | 10/11 |
| AF-65 | Use-case specifications for 006 Agent Configuration, 008 Test Chat and 009 Delivery (D) | M4 | 09/11 | 10/11 |
| AF-66 | UI prototype screenshots for 002, 003, 004, 005 and 007 use cases (D) | M3 | 10/11 | 11/11 |
| AF-67 | UI prototype screenshots for 006, 008 and 009 use cases (D) | M4 | 10/11 | 11/11 |
| AF-68 | Record and upload the narrated video demo of 007 (E) | M1 | 11/11 | 11/11 |
| AF-69 | AI Usage Report for Sprint 3 (F) | M5 | 08/11 | 11/11 |
| AF-70 | Weekly Report: Sprint 3 minutes and Jira screenshots (F) | M5 | 08/11 | 11/11 |
| AF-71 | Proofread all PA3 documents and export to PDF | M5 | 11/11 | 11/11 |
| AF-72 | Export git log, remove dependency folders, package `PA3-Group10.zip` and submit | M1 | 11/11 | 11/11 |

### 4.3 Schedule
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The schedule below follows the sprint dates on the Jira board. The PA2 version planned two weeks for each of Sprints 3 to 5. The Jira schedule recorded a Sprint 3 window of 08/11 to 11/11/2026. The meeting dates below come from the Sprint 3 minutes. The dates of Sprints 4 and 5 are not known yet, because the PA4 and PA5 assignments give a duration of two to three weeks but no deadline; they are set when each PA is released.

| Sprint | PA | Start | End | Status |
|---|---|---|---|---|
| Sprint 1 | PA1 | 10/10/2026 | 17/10/2026 | Closed |
| Sprint 2 | PA2 | 17/10/2026 | 24/10/2026 | Closed. All tasks were due by 20/10/2026. |
| Sprint 3 | PA3 | 08/11/2026 | 11/11/2026 | Jira schedule. Recorded submission deadline: 11/11/2026. |
| Sprint 4 | PA4 | TODO: set when PA4 is released | TODO | Planned |
| Sprint 5 | PA5 | TODO: set when PA5 is released | TODO | Planned |

Between Sprint 2 and Sprint 3 (25/10 to 07/11/2026), the team built the platform foundation and features 002 to 006 without Spec Kit, so that PA3 could implement Administration (007), which depends on them. The team held Sprint 3 Planning on 05/11/2026, Scrum meetings on 09/11 and 12/11, and Sprint Review on 14/11. The table below lists what each sprint delivers. Owners and due dates are assigned in Jira at each Sprint Planning meeting.

| Sprint | Tasks |
|---|---|
| Before Sprint 3 (done) | Choose the tech stack and write the design documents (architecture, modules, data model, API contract, UI design boards). Set up the code base. Implement Accounts & Profiles (002), AI-assisted Request Posting with AI brief generation (003), Wallet & Escrow (004), Proposals & Builder Selection (005) and Agent Configuration (006). |
| Sprint 3 (PA3) | Revise the Project Plan and the Vision Document and list the changes in `Changes.md`. Draw the use-case diagrams in Mermaid and write a use-case specification with UI prototype screenshots for every use case of the eight functional groups. Use Spec Kit to specify, plan and implement Administration (007) end to end, and record its narrated video demo. Produce Build 2. |
| Sprint 4 (PA4) | Revise the use-case specifications. Write the C4 System Context, Container and Component diagrams and the deployment diagram in Mermaid, based on `docs/analysis-and-design/architecture.md`. Use Spec Kit to implement Test Chat & Approval with knowledge-grounded test chat (008) and Delivery & Reviews with hosted agents, the public chat link, the website widget and the package download (009), including the generated tests. Record the video demo. Produce Build 3. |
| Sprint 5 (PA5) | Review and refine all Spec Kit generated test cases and add missing ones. Write the test plan, run the tests and write the bug report with the test summary. Fix defects, produce the release build and give the final demo of all eight functional groups. Write the reflective report. |

### 4.4 Build Plan
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

A build is a state of the `main` branch that contains a set of finished functional groups. Each build is tagged in the GitHub repository and tested by a member who did not write the features in it. Defects found in a build are logged as Jira tasks for the next sprint. Builds run on the local Docker setup described in `docs/analysis-and-design/dev-setup.md`. Sprints 1 and 2 covered documents and Spec Kit setup, so they have no build.

The PA2 plan expected Build 1 to contain only Accounts & Profiles and Request Posting. Because features 002 to 006 were built between Sprint 2 and Sprint 3, Build 1 contains five functional groups, and the later builds are renumbered by content. The table lists the merges on `main` that make up each build.

| Build | Sprint | Date | Content | Purpose | Status |
|---|---|---|---|---|---|
| Build 1 | Before Sprint 3 | 08/11/2026 | Platform foundation and design scaffold (PR #58, 30/10); Request Posting 003 (PR #60, #61, 04/11); Agent Configuration 006 (PR #62, 04/11); Wallet & Escrow 004 (PR #63, 05/11); Accounts & Profiles 002 (PR #64, 05/11); Proposals & Builder Selection 005 (PR #59, #65, 05/11); review fixes (PR #66, 06/11); frontend rebuilt from the design boards (PR #67, 08/11) | Test the client and builder flow up to a submitted agent version, with AI brief generation | Built. TODO: tag `build-1` and record the tester. |
| Build 2 | Sprint 3 | 11/11/2026 | Build 1 + Administration (007): builder approval, user blocking, violation reports with release, refund or dismiss, all transactions, template management | Test the administrator flow and the dispute decisions on held payments; the PA3 demo | Planned |
| Build 3 | Sprint 4 | TODO | Build 2 + Test Chat & Approval with RAG (008) and Delivery & Reviews with hosted agents (009) | Full feature test of all eight functional groups; the PA4 demo | Planned |
| Release build | Sprint 5 | TODO | Build 3 + defect fixes | Final regression test and the PA5 demo of all features | Planned |

