# AgentForge Project Plan

<!-- PA2-2026, part A. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the sign-off line directly under every heading. -->

## 1. Introduction
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge is a web marketplace where clients hire builders to create custom text-based AI agents. The application has three user roles: Client, Builder and Admin. Clients describe their needs, compare proposals, select a builder and evaluate the submitted agent. Builders configure, revise and deliver agents through no-code forms, while administrators supervise builder access, templates, reports and simulated transactions.

This Project Plan provides a shared basis for planning and monitoring the team's work during the CS300 course. It defines the project goals, scope, deliverables and assumptions, followed by the team organization, risks, sprint schedule and build plan. The initial PA2 plan will be revised in PA3 after teaching-assistant feedback.

## 2. Project Overview
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

<!-- AF-24. Sources: the product scope in docs/onboarding/README.md;
     PA1 proposal Sections 1 and 2; PA2 assignment Section A. -->

### 2.1 Goals
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

1. Help clients turn a business need into an editable, structured project brief through AI-assisted follow-up questions.
2. Enable builders to configure and revise agents using standard forms, reusable skills, a personal skill library and versioned JSON configurations.
3. Connect requirements, builder selection, client testing, approval, simulated payment release and package delivery in one visible workflow.

### 2.2 Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients publish a project brief, compare proposals and select a builder, which places the agreed amount on hold in a simulated platform wallet. The builder configures the agent and submits a version for the client to test. The client approves it or requests changes; approval releases the held payment and enables the client to download the agent and run it independently. Administrators oversee the marketplace and handle reports involving held funds.

The scope consists of the eight functional groups defined in the team's product direction:

| Functional group | Planned behavior |
|---|---|
| Accounts & Profiles | Users register, sign in and select a role. Builders maintain profiles with skills, projects and ratings, and require administrator approval before participating. |
| AI-assisted Request Posting | Clients describe a need, answer follow-up questions, review and edit the generated brief, set a budget and deadline, and publish the request. |
| Proposals & Builder Selection | Builders browse and filter requests and submit proposals with quoted prices. Clients compare proposals and builder profiles before selecting a builder. |
| Agent Configuration (no-code) | Builders choose templates and configure instructions, sample answers, documents, handoff rules and API actions with mock responses. Skills have a name, when-to-use conditions and their own instructions, documents and actions; builders save them in a personal library. Each submitted JSON configuration creates a new version. |
| Test Chat & Approval | Clients test the latest submitted version within a message limit, approve it or request up to two revisions, and provide feedback through project notes. |
| Wallet & Escrow (simulated) | Demo top-ups fund simulated wallets. Selecting a builder holds the agreed payment; client approval transfers 90% to the builder and records 10% as the platform fee. Cancellation before submission refunds the held amount, and transaction history records the movements. |
| Delivery & Reviews | Clients download approved agent packages and run them with their own API key. Clients and builders can exchange star ratings and written reviews. |
| Administration | Administrators approve or block builders, manage templates, handle violation reports, decide how held funds are handled when resolving reports, and inspect transaction records. |

The two AI features are **AI brief generation**, which produces goals, required documents, sample questions and scope after two or three follow-up questions, and **knowledge-grounded test chat (RAG)**, which selects a relevant skill, retrieves client documents and can trigger configured handoff rules or API actions.

**Out of scope.** Production hosting or operation of delivered agents, real payment gateways, builder-supplied custom code plugins, real-time chat, custom source-code export, a store of ready-made agents and model fine-tuning are outside the project scope. The downloadable standard runner supports client-side use of the configuration.

### 2.3 Deliverables
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The intended software deliverables are the AgentForge web application and approved agent ZIP packages for client-side use. Each package contains `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`; the client supplies their own AI provider API key.

PA2 deliverables include the initial Project Plan and Vision Document, Spec Kit initialization artifacts, training evidence, the AI Usage Report and sprint meeting reports. Submission artifacts include Markdown sources, exported PDFs and Git history. The plan and vision will be revised in PA3, and the final sprint includes a demonstration of the project features. Build dates and the detailed schedule belong to Section 4.

### 2.4 Assumptions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

1. Payments use simulated balances, with no connection to a real payment gateway.
2. Clients have a suitable local runtime environment and their own AI provider API key to operate the downloaded agent package.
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

The team has identified four risks. Each risk has a mitigation, and the owner of the risk reports it to M1 as soon as it is known.

| Risk | Mitigation |
|---|---|
| A member cannot finish a task on time. | The backup member from section 3.1 takes over the task, or M1 rebalances the workload at the next Scrum meeting and updates the due date in Jira. |
| A pull request is not reviewed before the course deadline. | Each member opens the pull request at least one day before the due date. M5 proofreads and M1 merges before the deadline. |
| The scope grows beyond the agreed features. | The scope is the eight functional groups and two AI features in the product scope. Ideas outside this scope are recorded as proposals and enter the documents only after M1 agrees. |
| A tool is unfamiliar to part of the team, such as Spec Kit, Mermaid or PDF export. | Each member completes the Spec Kit training task and submits evidence. The PDF export follows the process used for PA1. |

## 4. Project Plan
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

### 4.1 Process
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The project follows Scrum. Each Project Assignment is one sprint, so the five PAs map to five sprints. Each sprint starts with Sprint Planning, has Scrum meetings during the sprint, and ends with Sprint Review. Each Jira task has one owner, a due date and a status that matches the real progress. Every task has one branch and one pull request, and each pull request is reviewed by another member.

### 4.2 Sprint 2 Tasks
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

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
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Sprint 1 (PA1) ran from 10/10/2026 to 17/10/2026. Sprint 2 (PA2) runs from 17/10/2026 to 20/10/2026, with the Sprint 2 Planning meeting after the Sprint 1 Review on 16/10/2026. TODO: the dates for Sprints 3 to 5 (PA3 to PA5) are not in the repository. Each sprint is planned at 2 to 3 weeks, as the assignment suggests.

### 4.4 Build Plan
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

TODO: the number of builds for testing and the date of each build are not decided yet. The final sprint (PA5) includes a demo of all features, so the builds must be planned across the five sprints. M1 will decide this before the PA2 submission.
