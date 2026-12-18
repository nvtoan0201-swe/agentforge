# AgentForge Vision Document

<!-- PA2-2026, part B. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the "Performed by" line directly under every heading, and fill in only names the team gives.
Section 5 numbering is fixed: 5.1-5.7 non-AI features, 5.8 workflow diagrams, 5.9-5.10 AI features. Do not renumber without M1. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 17/10/2026 | Nguyễn Văn Toàn | docs: add vision document skeleton for PA2 (AF-47) |
| 1.1 | 17/10/2026 | Nguyễn Minh Quân | docs: write AI feature descriptions (AF-39) |
| 1.2 | 17/10/2026 | Nguyễn Minh Quân | docs: write product overview (AF-37) |
| 1.3 | 18/10/2026 | Dương Văn Phước | docs: write Client-Admin product positioning (AF-35) |
| 1.4 | 18/10/2026 | Dương Văn Phước | docs: restore three-role product positioning (AF-35) |
| 1.5 | 18/10/2026 | Bế Trọng Cường | fix: move to pa2/vision-document.md and fix attribution (AF-34) |
| 1.6 | 18/10/2026 | Nguyễn Thế Phát | docs: write stakeholder and user descriptions in vision document (AF-36) |
| 1.7 | 18/10/2026 | Nguyễn Thế Phát | docs: use member ID prefix in section 3 attribution lines (AF-36) |
| 1.8 | 19/10/2026 | Nguyễn Thế Phát | docs: add workflow diagrams in vision document (AF-40) |
| 1.9 | 19/10/2026 | Nguyễn Thế Phát | docs: write non-functional requirements in vision document (AF-41) |
| 1.10 | 20/10/2026 | Dương Văn Phước | docs: write non-AI product features (AF-38) |
| 1.11 | 20/10/2026 | Nguyễn Thế Phát | docs: address M1 review on non-functional requirements (AF-41) |
| 1.12 | 23/10/2026 | Nguyễn Văn Toàn | docs: run approved agents on the platform in the PA2 Vision and Project Plan |

## 1. Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 1.1 Purpose
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

This document is the Vision Document for AgentForge in Project Assignment 2 (PA2-2026). It restates and formalises the product vision so that all subsequent analysis, design and implementation work in the sprint shares the same understanding of what the product is, who it serves and what it must deliver.

AgentForge is a web marketplace where clients hire builders to create custom AI agents. The platform connects three actors — clients, builders and administrators — in one visible workflow: a client describes a business need, the platform's AI generates a structured project brief, builders submit proposals, the client selects a builder and deposits payment into a simulated wallet, the builder configures the agent through forms, the client test-chats and approves or requests changes, and finally payment is released and the approved agent goes live on the platform, where the client shares it with their own customers through a public chat link or a website widget, or downloads it as a package to run in their own environment.

The document serves three concrete purposes. First, it anchors the team to the agreed product scope defined in the onboarding guide and the PA1 proposal, so that design decisions and sprint tasks trace back to a single source of truth. Second, it gives reviewers, instructors and new team members a concise reference for the product's goals, actors, core flow and AI features before reading detailed specifications. Third, it establishes the vocabulary and boundaries — what is in scope and what is explicitly out of scope — that later sections of this document and the specifications build upon.

### 1.2 References
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The following documents are the authoritative sources for the vision restated in this document. When a later section appears to conflict with one of these sources, the source listed here takes precedence.

| # | Document | Location | What it provides |
|---|----------|----------|------------------|
| 1 | Onboarding guide — "Định hướng sản phẩm" | `docs/onboarding/README.md` | The single source of truth for product scope: the main flow, three actors, eight functional groups, two AI features, and the out-of-scope list. |
| 2 | Project Proposal (PA1-2026) | `docs/requirements/project-proposal.md` | The original proposal describing the problem, the AgentForge concept, target users, the eight functional groups and the two AI features. |
| 3 | Team Contract | `docs/management/team-contract.md` | Team roles, responsibilities, communication plan, work schedule and documentation standards. |
| 4 | App Survey | `docs/requirements/app-survey/app-survey.md` | Competitive survey of Project Hunter and Agent.ai, informing product positioning and feature decisions. |
| 5 | Sprint 1 Review | `docs/management/sprint-1/sprint-review.md` | What went well and wrong in Sprint 1, lessons learned and any scope direction confirmed with the instructor. |
| 6 | AGENTS.md | `AGENTS.md` | Repository rules: project context, scope, security, documentation and coding standards, and the definition of done. |
| 7 | CONTRIBUTING.md | `CONTRIBUTING.md` | Git workflow, branch naming, commit conventions and the pull-request review process. |

## 2. Positioning
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge is a web marketplace where clients hire builders to create custom text-based AI agents. The application has three user roles: Client, Builder and Admin. Clients define their needs, select a builder and evaluate the submitted agent; builders configure and revise agents; administrators oversee builder access, templates, reports and simulated transactions.

<!-- AF-35. Sources: the product scope in docs/onboarding/README.md;
     client and builder needs in PA1 proposal Sections 1 and 2.1;
     competitor descriptions in PA1 app-survey Sections 1 and 2. -->

### 2.1 Problem Statement
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Item | Description |
|---|---|
| The problem of | Clients without technical experience find it difficult to describe an AI-agent requirement, select a suitable builder and evaluate the delivered result before payment is released. |
| affects | Small businesses and shops needing custom text-based AI agents, and the builders who configure those agents. |
| the impact of which is | Unclear briefs and acceptance criteria make it difficult for clients and builders to agree on whether the delivered agent meets the request. |
| a successful solution would be | A marketplace that supports structured briefs, builder selection and client testing before approval releases the held payment and puts the approved agent online for the client's customers without any coding. |

### 2.2 Product Position Statement
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Item | Description |
|---|---|
| For | Small businesses and shops that need a custom text-based AI agent. |
| Who | Need help specifying their requirements, hiring a builder and evaluating an agent before approving payment release. |
| The product name | AgentForge, a web marketplace for commissioning custom AI agents. |
| That | Connects AI-assisted request posting, proposals and builder selection, no-code configuration, client testing and hosting of the approved agent in one project workflow. |
| Unlike | The surveyed Project Hunter bounty marketplace and BuilderPack's catalog of actions for HubSpot Agent Builder. |
| Our product | Combines hiring with versioned no-code configuration and reusable skills, client test chat before simulated escrow release, and approved agents that run on the platform behind a shareable chat link or website widget, with an optional package that clients run with their own API key. |

The client and builder needs are grounded in the [PA1 Project Proposal](../project-proposal.md#1-introduction). The alternatives are described in the [PA1 App Survey](../app-survey/app-survey.md): Project Hunter's observed screens cover a bounty marketplace, while the surveyed BuilderPack pages document actions used with HubSpot Agent Builder. This comparison describes observed product focus and AgentForge's planned positioning; it does not establish that either alternative lacks similar capabilities or that AgentForge performs better.

## 3. Stakeholder and User Descriptions
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

<!-- AF-36. Stakeholder summary, user summary, user environment, key needs, alternatives and competition (reference the PA1 app survey). -->

This section describes the stakeholders and direct users of AgentForge, the operating environments in which they use the platform, share hosted agents and run exported agents, their core needs, and the existing alternatives surveyed in PA1.

### 3.1 Stakeholder Summary
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

Three stakeholder groups have a direct interest in AgentForge, and each group also acts as a direct user role in the system ([PA1 Project Proposal, Section 2.1](../project-proposal.md#21-target-users)):

- **Clients:** Small businesses and shops that commission custom text-based AI agents to answer recurring customer questions, use business documents, or assist with routine inquiries. Clients provide requirements, supporting documents, a budget, and a deadline, evaluate submitted agents before payment is released, and share the approved agent with their own customers through the platform or run the agent package in their own environment.
- **Builders:** Freelancers who turn an accepted project brief into a working agent configuration through the platform's no-code forms. Builders organize agent capabilities into modular skills, maintain a personal skill library for reuse across projects, submit versioned JSON configurations, and receive payment upon client approval.
- **Administrators:** Platform staff who supervise marketplace activity. Administrators approve or block builder accounts, maintain starter configuration templates, review violation reports, inspect transaction records, and decide how funds held in the simulated escrow are handled when resolving reported issues.

In addition, **visitors**, the clients' own customers, use hosted agents through a public chat link or a website widget. Visitors do not register and have no role in the marketplace, so they are indirect users rather than a stakeholder group.

### 3.2 User Summary
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

| User | Characteristics | Main needs |
|---|---|---|
| **Client** | Small business and shop owners without technical experience who need a custom text-based chatbot or agent grounded in their business documents. | Describe a business need in natural language, review and edit an AI-generated project brief, compare builder proposals, test the submitted agent in a knowledge-grounded chat before approving payment release, and put the approved agent in front of their customers without coding, through a shareable chat link or a website widget, or download the package to run with their own API key. |
| **Builder** | Freelancers experienced in configuring AI agents using instructions, sample answers, uploaded documents, human handoff rules, modular skills, and API actions. | Browse and filter open requests, submit priced proposals, configure and revise versioned agents from templates without coding, save and reuse skills in a personal skill library, and receive the 90% payout upon client approval. |
| **Administrator** | Platform staff responsible for overseeing builder access, starter templates, violation reports, and simulated wallet transactions. | Approve or block builders, manage available agent templates, review violation reports, decide how held escrow funds are handled when resolving reports, and inspect transaction history. |
| **Visitor** (indirect) | Customers of a client who open the client's hosted agent; no account and no technical knowledge. | Ask questions in a simple chat window on the client's website or chat page and receive answers grounded in the client's documents, or a handoff message when a person must help. |

### 3.3 User Environment
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

AgentForge is a web application accessed through standard desktop browsers (Windows, macOS, Linux) and mobile browsers (Android, iOS) ([PA1 Project Proposal, Section 2.2](../project-proposal.md#22-environments)). A desktop browser is the primary environment for detailed tasks such as reviewing project briefs, uploading documents, and configuring agent instructions, skills, and API actions. A mobile browser supports browsing requests, checking proposals, and reading project updates.

An active internet connection is required to access the marketplace, generate AI-assisted project briefs, and evaluate submitted agents in the knowledge-grounded test chat. After the client approves a delivery, the agent runs on the platform. Visitors reach it from any modern desktop or mobile browser, either through its public chat link or through a chat widget that the client adds to an existing website by pasting one line of HTML, which website builders that allow custom HTML support. Clients who prefer to self-host can instead download the exported `.zip` package (`agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, and `README.md`), which runs outside the platform in a client-controlled environment equipped with the required Python runtime, dependencies, and the client's own AI provider API key.

### 3.4 Summary of Key Stakeholder and User Needs
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

The core needs below are derived from the [PA1 Project Proposal (Sections 2.1–2.2)](../project-proposal.md#2-target-users-and-environments) and the observed screens in the [PA1 App Survey (Sections 1.3 and 2.3)](../app-survey/app-survey.md):

1. **Client needs:** Clients without technical backgrounds need guided support to turn rough ideas into a clear, structured project brief (covering the goal, required documents, sample questions, and scope) and to set a budget and deadline before publishing, similar to the guided bounty creation form with AI quality checks and completion checklists observed in Project Hunter (App Survey Section 1.3, Figure 1.7). They also need a way to compare builder proposals, hold the agreed amount in a simulated wallet escrow with clear stage tracking (Figure 1.9), test the latest submitted agent version against their uploaded documents in a test chat (with up to two revision requests and project notes), and make the approved agent available to their customers without coding, through a hosted chat link or website widget paid per answer from the simulated wallet, with a ready-to-run package as an option for self-hosting.
2. **Builder needs:** Builders need a filterable feed of open requests showing budgets, deadlines, and deliverable summaries so they can find matching work and submit proposals, as seen in Project Hunter's marketplace feed (App Survey Section 1.3, Figure 1.8). During development, builders need starter templates (Figure 1.6; Figure 2.4) and structured no-code forms to configure instructions, sample answers, documents, human handoff rules, and API actions with mock responses, inspired by BuilderPack's categorized action cards, explicit input-output definitions, and simulated tool test mode (App Survey Section 2.3, Figures 2.2–2.5). Builders also need to split agents into modular skills, save those skills in a personal library for reuse in future projects, submit versioned JSON configurations, and receive payment upon approval.
3. **Administrator needs:** Administrators need administrative tools to approve or block builder accounts before builders participate in the marketplace, manage official configuration templates, review violation reports, decide the outcome of funds held in simulated escrow when a report requires intervention, and inspect simulated transaction records ([PA1 Project Proposal, Section 2.1](../project-proposal.md#21-target-users)).

### 3.5 Alternatives and Competition
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

The PA1 survey examined two existing products related to AgentForge ([PA1 App Survey, Sections 1.3 and 2.3](../app-survey/app-survey.md)):

- **Project Hunter ([App Survey, Section 1.3](../app-survey/app-survey.md#13-screenshots)):** Project Hunter is a web marketplace for commissioning custom AI agents through bounties. The surveyed screens show a landing page with platform metrics, a three-step engagement model, and a cost calculator (Figure 1.1); Google OAuth and email sign-in with client and developer account options (Figure 1.2); a role-based user dashboard for Hunters and Posters (Figure 1.3); industry catalogs and real-estate use cases (Figures 1.4–1.5); a bounty template library with category filters, complexity badges, reward ranges ($500–$3,000), and delivery timeframes (Figure 1.6); a bounty creation form with deliverables, reward settings, an AI Quality Check assistant, and completion checklists (Figure 1.7); a filterable bounty feed with reward badges and applicant counters (Figure 1.8); a bounty detail page combining specifications with an Escrow Protection tracker (*Funded, In Progress, Under Review, Releasing, Released*) and a file dropzone for submitting agent code and evaluation results (Figure 1.9); a developer portal showing sample Python code for frameworks such as LangChain and OpenAI (Figure 1.10); and a hunter leaderboard (Figure 1.11). In the surveyed screens, developers build agents in external code frameworks and upload files rather than configuring agents through in-platform no-code forms, and an in-browser client test chat was not observed.
- **Agent.ai / BuilderPack ([App Survey, Section 2.3](../app-survey/app-survey.md#23-screenshots)):** During the survey on 12 October 2026, `agent.ai` redirected to `builderpack.com` (BuilderPack). The surveyed screens present BuilderPack as a pack of 19 AI actions across four categories (*Company research, Social & web intelligence, Content generation, Utilities*) that install into HubSpot Agent Builder through one HubSpot OAuth connection (Figures 2.1–2.2). Each action card opens a detail page showing a usage example, required inputs (such as `instructions` as the full prompt and `llm_engine` to select a language model), and return outputs (Figure 2.3), while the Use Cases page shows example agents and the actions they are "Built on" (Figure 2.4). The setup guide and install page explain that builders add BuilderPack tools on an agent's Actions tab and that the editor's test mode simulates those tools, but accessing the agent editor, adding knowledge, or running an agent requires a HubSpot Professional or Enterprise portal (Figures 2.5–2.6). The surveyed BuilderPack pages do not show user sign-in, builder profiles, a client-to-builder hiring workflow, proposals, escrow payments, or a standalone agent package download.

**How AgentForge compares:** Unlike Project Hunter—where the surveyed workflow focuses on bounty posting, external code submission, and escrow tracking—and unlike BuilderPack—where the surveyed pages provide a catalog of AI actions tied to a paid HubSpot portal—AgentForge connects AI-assisted request briefs, builder proposals, form-based no-code configuration with reusable skills and a personal skill library, a knowledge-grounded RAG test chat before simulated escrow release, and hosting of the approved agent behind a public chat link or website widget, with an optional downloadable `.zip` package that clients run in their own environment with their own API key.

## 4. Product Overview
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

<!-- AF-37. Product perspective, assumptions and dependencies. -->

### 4.1 Product Perspective
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

AgentForge is an independent web marketplace and is not part of a larger system. It connects clients who need a custom AI agent with builders who configure that agent through no-code forms, and it gives administrators the tools to supervise the marketplace. The platform calls an external AI provider for brief generation, for the test chat and for hosted agents, and it handles payments through its own simulated wallet. After approval, AgentForge runs the client's agent: visitors chat with it through a public link or a widget embedded in the client's website, and each answer is charged to the client's simulated wallet. Clients may also download the agent and run it in their own environment.

### 4.2 Assumptions and Dependencies
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The vision in this document holds under the following assumptions:

1. Payments and the wallet are simulated. Users top up with demo balances, and no real payment gateway is connected. Usage charges for hosted agents are also simulated.
2. Hosted agents use the platform's AI provider key. Clients who choose to self-host the downloaded agent have their own API key from an AI provider.
3. The MVP supports only text-based agents, each configured for an individual client.

AgentForge depends on the following external components:

1. An external AI provider, which powers AI brief generation, the knowledge-grounded test chat and hosted agents.
2. A modern web browser, which clients, builders and administrators use to access the platform.
3. A Python runtime on the client's machine, only when the client self-hosts the downloaded agent package.
4. The HTTPS business APIs that builders configure as API actions, which hosted agents call when answering visitors.

## 5. Product Features
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

<!-- AF-38 covers the non-AI parts of all eight functional groups below.
     Section 5.2 contains separate paragraphs for request review/publication and
     proposals/builder selection, preserving the fixed subsection numbering.
     Each feature paragraph describes what it does, why it is needed and who
     benefits. Diagrams and AI descriptions remain in Sections 5.8-5.10. -->

### 5.1 Accounts & Profiles
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients and builders register and sign in to access the marketplace, while administrators oversee builder access. Builders maintain profiles describing their skills, past projects and ratings, and require administrator approval before participating as approved builders. These profiles provide information clients need when comparing potential collaborators. Clients benefit from a clearer basis for selecting a builder, builders can present their experience, and administrators can control builder participation.

### 5.2 Proposals & Builder Selection
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Request review and publication:** Clients review and edit the generated brief before it is published. They set the budget and deadline, then publish the request so builders can assess the work. This review step keeps the description and project constraints under the client's control. Clients benefit from communicating their intended requirements, while builders receive a structured request on which to base a proposal.

**Proposals and builder selection:** Builders browse and filter published requests, then submit proposals describing their offer and quoted price. Clients compare the proposals and builder profiles before selecting a builder. This step establishes the intended work before the agreed payment is held in escrow. Builders benefit from finding requests suited to their skills, while clients can make an informed hiring choice.

### 5.3 Agent Configuration (No-code)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Builders start from a template and use forms to configure instructions, sample answers, uploaded documents, human handoff rules and API actions with mock responses. They can divide the agent into named skills, each with a when-to-use description and its own instructions, documents and actions. Builders save skills to a personal library for reuse in later projects. The agent configuration is stored as JSON, and each submission creates a new version. This consistent configuration process helps builders reuse work while giving clients a traceable record of submitted changes.

### 5.4 Test Chat & Approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients use the test chat to evaluate the latest submitted agent version within a message limit. They approve the result or request changes, with up to two revision requests. Project notes record feedback and coordination between the client and builder. This acceptance process gives clients a way to evaluate the work before payment is released and gives builders a clear basis for revisions.

### 5.5 Wallet & Escrow (Simulated)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Users have simulated wallets with demo top-ups and a transaction history. When a client selects a builder, the platform holds the agreed payment in escrow. Client approval transfers 90% to the builder and records 10% as the platform fee. Cancellation before submission refunds the held amount to the client. Each answer given by a hosted agent is charged to the client's wallet. These recorded movements help clients understand the payment state, give builders a defined payment-release condition and allow administrators to inspect transactions.

### 5.6 Delivery & Reviews
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

After approval, the platform hosts the approved agent. The client shares it with customers by sending a public chat link or by pasting a one-line widget code into their website, and can pause it, set a daily message limit, see usage and read visitor conversations. In hosted use, API actions call the builder-configured HTTPS endpoints instead of returning mock responses. As an option for self-hosting, the client can download a ZIP package containing `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example` and `README.md`, which provides the configuration, supporting documents, standard runner, dependencies and setup instructions needed to run the agent in their own environment with their own AI provider API key. Clients and builders can exchange star ratings and written reviews. Clients without technical skills benefit from an agent their customers can use immediately, builders receive feedback on completed work, and the reviews help users assess future collaborators.

### 5.7 Administration
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Administrators approve or block builders and manage the templates available for agent configuration. They review violation reports and decide how held funds are handled when resolving reported issues. Transaction records provide visibility into simulated payments for this oversight work. These controls help administrators manage marketplace participation and reported problems, while clients and builders benefit from a defined process for handling issues.

### 5.8 Workflow Diagrams
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

<!-- AF-40 (M3). 1-2 Mermaid diagrams of the main user workflows. -->

**Diagram 1: End-to-End Marketplace Workflow (From Client Request to Agent Delivery)**

```mermaid
flowchart TB
    A["Client describes need"] --> B["AI asks 2-3 follow-up questions"]
    B --> C["AI generates structured brief"]
    C --> D["Client edits brief, sets budget and deadline, and publishes"]
    D --> E["Builders send proposals"]
    E --> F["Client selects builder"]
    F --> G["Simulated wallet holds escrow deposit"]
    G --> H["Builder configures versioned no-code agent"]
    H --> I["Client tests agent in test chat"]
    I -->|Approve| J["Payment released: 90% builder, 10% platform fee"]
    I -->|"Request changes (max 2)"| H
    J --> K["Agent goes live on the platform"]
    K --> L["Client shares chat link or website widget with customers"]
    K -.->|optional| M["Client downloads agent ZIP and runs with own API key"]
```

*Figure 5.1: Main workflow from the client's initial need description and AI-generated brief through proposal selection, simulated wallet escrow, no-code agent configuration, test chat approval (with up to two revision requests), payment release, hosting of the approved agent for the client's customers, and the optional ZIP package download.*

**Diagram 2: Knowledge-Grounded Test Chat (RAG) Workflow**

```mermaid
flowchart TD
    Q["Client asks a question in test chat"] --> S["Agent picks the matching skill"]
    S --> R["Search client's uploaded documents"]
    R --> D{"Relevant answer found?"}
    D -->|Yes| A["Compose answer grounded in documents"]
    D -->|No| H["Trigger human handoff rule"]
    A --> X{"API action needed?"}
    X -->|Yes| API["Call API action or mock response"]
    X -->|No| End["Reply to client"]
    API --> End
    H --> End
```

*Figure 5.2: Knowledge-grounded test chat flow showing how the agent selects the matching skill, searches the client's uploaded documents, applies human handoff rules or simulated API actions when needed, and returns a grounded reply.*

### 5.9 AI Brief Generation
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

<!-- AF-39 (M4). AI feature 1 of 2. -->

AI brief generation turns a client's rough, free-form description of a need into a structured project brief. Before drafting, the AI asks the client two or three follow-up questions about missing or unclear points, then produces a brief that covers the goal of the agent, the documents it needs, sample questions it should answer, and its scope. This feature is needed because many clients cannot write clear technical requirements, while builders need a clear brief before they can estimate the work and send a proposal. Clients benefit from guided request writing and keep full control, since they can edit the brief, set a budget and deadline, and then publish it; builders benefit because every request arrives in the same clear structure.

### 5.10 Knowledge-Grounded Test Chat (RAG)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

<!-- AF-39 (M4). AI feature 2 of 2. -->

The knowledge-grounded test chat lets a client talk to the latest submitted version of an agent, within the project's message limit, before approving it. For each question, the AI selects the skill whose "when to use" description matches the question, searches the documents the client uploaded for relevant passages, and writes an answer grounded in those passages; it can also trigger the builder's human handoff rules and API actions, which return mock responses during testing. This feature is needed because a client cannot judge an agent by reading its configuration, and payment should only be released after the client has seen the agent answer realistic questions correctly. Clients benefit because they can check answers against their own documents before approval, and builders benefit from concrete feedback before they submit a revision.

## 6. Non-Functional Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

<!-- AF-41 (M3). Quantify where possible, for example "page load time < 2 seconds". Security must match AGENTS.md section 4. -->

This section defines the measurable non-functional requirements for AgentForge across standards compliance, performance, security, platform compatibility, and other software quality attributes.

### 6.1 Standards
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

- **Product format standards (agent configuration and package format):** 100% of agent configurations MUST be stored as JSON (`agent.json`) and validated against the platform's JSON schema before saving a version. Every exported delivery archive MUST be a `.zip` file containing all 6 standard items: `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, and `README.md`.
- **Project process standards (documentation and visual rules):** 100% of project deliverables MUST be written in English Markdown, include a `Performed by / Reviewed by / Edited by` attribution line directly under every `##` and `###` heading, use Mermaid for diagrams, and keep all embedded PNG screenshots under `1 MB` with a caption line below each figure ([AGENTS.md, Sections 5–6](../../../AGENTS.md#5-documentation-rules)).
- **Project process standards (version control and review workflow):** 100% of repository changes MUST be submitted through a pull request from a task branch named `<type>/AF-<id>-<short-description>`, use Conventional Commits containing the Jira key (`AF-<id>`), and receive at least 1 approving review before being merged into `main` ([AGENTS.md, Section 3](../../../AGENTS.md#3-git-workflow)).

### 6.2 Performance Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

- **Page load time:** Main marketplace pages MUST load in **under 2 seconds (`< 2 s`)** on a standard 4G network connection (tested under a 4G throttling profile of `9 Mbps` download, `1.5 Mbps` upload, and `150 ms` round-trip latency).
- **Concurrent users:** The web platform MUST support at least **100 concurrent users** browsing requests, configuring agents, running test chats, and chatting with hosted agents without unhandled server errors.
- **Test chat response time:** A knowledge-grounded test chat reply MUST complete platform processing (skill selection, document retrieval, and prompt assembly) in **under 10 seconds (`< 10 s`)** per question, excluding the external AI provider's own response time.
- **Document upload limits:** Client document uploads MUST enforce a maximum file size of **at most 10 MB per file** and a maximum count of **at most 20 files per agent**.
- **Test chat session limit:** Each test chat session MUST enforce a cap of **at most 50 messages per test session**.
- **Hosted agent response time and limits:** A hosted agent reply MUST complete platform processing in **under 10 seconds (`< 10 s`)** per question, excluding the AI provider's and external APIs' response time. Each visitor conversation MUST be capped at **50 messages**, and each hosted agent MUST enforce a client-configurable **daily message limit** in addition to a platform-wide daily limit.

### 6.3 Security Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

All security rules follow [AGENTS.md, Section 4](../../../AGENTS.md#4-security) and [Section 7](../../../AGENTS.md#7-coding-rules):

- **Secret management:** **0** API keys, passwords, tokens, or credentials may be committed to Git history or printed in logs, documentation, screenshots, or test fixtures. All runtime secrets MUST be loaded from a gitignored `.env` file, while `.env.example` contains variable names only.
- **Exported package key isolation:** **0** platform AI provider keys may be included in exported `.zip` agent packages; 100% of exported agents MUST read the AI provider API key from the client's own local `.env` file.
- **No builder code execution:** 100% of builder agent submissions MUST be declarative JSON files validated on the server side against the configuration schema; the platform MUST execute **0** lines of builder-provided code.
- **Server-side input validation:** 100% of user-supplied inputs (form fields, query parameters, JSON payloads, and uploaded document files) MUST be validated on the server side before processing or database persistence.
- **Outbound HTTP call safety:** 100% of outbound HTTP requests triggered by agent API actions MUST allow `https` URLs only; resolve DNS and block `localhost`, IPv4 private/loopback/link-local ranges (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`), and IPv6 loopback/link-local/ULA ranges (`::1/128`, `fe80::/10`, `fc00::/7`) on both the initial request and every redirect target to prevent SSRF and DNS rebinding; and enforce a **connect timeout of at most 5 seconds (`<= 5 s`)**, a **read timeout of at most 10 seconds (`<= 10 s`)**, a **maximum response body size of 5 MB (`<= 5 MB`)**, and **at most 2 redirects**. In the test chat, API actions MUST return their mock responses; live calls are made only by hosted agents and exported packages.
- **Hosted agent public access:** 100% of visitor-facing endpoints MUST be reachable only through an unguessable agent key of at least **128 bits** of randomness and a per-conversation token, MUST enforce per-conversation and per-IP rate limits, and MUST NOT expose the client's account data, wallet balance or other visitors' conversations. Clients MUST be able to pause a hosted agent or replace its key, and the old key MUST stop working immediately.

### 6.4 Platform Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

- **Web browser and OS compatibility matrix:** The AgentForge web application MUST operate on the **latest 2 stable major versions** of Google Chrome, Mozilla Firefox, Microsoft Edge, and Apple Safari across **3 desktop operating systems** (Windows 10+, macOS 13+, and Ubuntu 22.04+ Linux) for brief authoring, document management, and no-code agent configuration, and on Chrome for Android and Safari for iOS across **2 mobile operating systems** (Android 12+ and iOS 16+) for browsing requests, reviewing proposals, and checking project status ([PA1 Project Proposal, Section 2.2](../project-proposal.md#22-environments)).
- **Exported agent runtime environment:** Approved agent `.zip` packages MUST run outside the platform in any client-controlled environment with **Python 3.10+**, the packages listed in `requirements.txt`, and an AI provider key in `.env`, requiring **0** ongoing runtime connections to the AgentForge server after download.
- **Hosted agent sharing:** The public chat link MUST work in every browser listed above without sign-in, and the website widget MUST be added to a client website by pasting **1** `<script>` line, with **0** other code changes on that website.

### 6.5 Other Quality Attributes
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát

- **Reliability (Transaction and State Integrity):** The platform MUST record **0** lost, partial, or duplicated simulated wallet, escrow and hosted-usage transactions, and **100%** of project and escrow state transitions MUST be persisted atomically and remain auditable in the transaction history log.
- **Maintainability (Version Immutability and Skill Reusability):** **100%** of submitted agent configuration versions (`v1`, `v2`, ...) MUST be stored immutably and remain individually retrievable by version number, and **100%** of skills saved in a builder's personal skill library MUST be reusable in another project without re-entering the skill's instructions, "when to use" condition, documents, or API actions.
- **Testability (Mock Isolation and Automated Verification):** **100%** of configured API actions MUST support a mock response mode, **0** live HTTP calls may be sent to external third-party endpoints when running in test mode, and **100%** of feature or bug-fix pull requests MUST include new or updated automated tests that pass before merge ([AGENTS.md, Section 8](../../../AGENTS.md#8-testing)).
