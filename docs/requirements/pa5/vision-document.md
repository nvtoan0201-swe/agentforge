# AgentForge Vision Document

**Project Assignment:** PA5-2026 · Group 10

## Revision History
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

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
| 1.13 | 11/11/2026 | Dương Văn Phước | docs: detail PA3 vision requirements (AF-59) |
| 1.14 | 11/11/2026 | Dương Văn Phước | docs: clarify blank agent draft option (AF-59) |
| 1.15 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |
| 1.16 | 23/12/2026 | Dương Văn Phước | Align the eight delivered groups, workflows and acceptance limits with PA5 (AF-104) |

## 1. Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 1.1 Purpose
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

A shop owner wants an agent that answers questions about prices and delivery. Before paying the builder, the owner needs to try those questions, see which document supports each answer and ask for corrections. AgentForge connects that decision to payment and hosting. Approval releases the held price and puts the same version the owner tested online.

This final vision describes the eight functional groups on `main` at `0680128`. Client, Builder and Admin are account roles. Visitors use an approved agent without joining the marketplace. Section 5 describes what each person can do. Section 6 distinguishes enforced limits from quality targets that still require measurement.

### 1.2 References
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Source | What to check |
|---|---|
| [PA1 proposal](../project-proposal.md) and [app survey](../app-survey/app-survey.md) | Original problem, user groups and observed alternatives. |
| [PA3 vision](../pa3/vision-document.md) and [use-case model](../use-cases/use-case-model.md) | Baseline and traceability for FR-01 through FR-36. |
| [Permissions](../../analysis-and-design/auth-and-permissions.md), [state machines](../../analysis-and-design/state-machines.md) and [architecture](../../analysis-and-design/architecture.md) | Access, project transitions, AI execution and cost assumptions. |
| [PA5 changes](Changes.md), [demo script](../../onboarding/pa5-demo-script.md) and [test cases](../../test/test-cases/) | Product corrections, demonstration scenarios and recorded outcomes. |

## 2. Positioning
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge is a web marketplace where clients hire builders to create custom text-based AI agents. The application has three user roles: Client, Builder and Admin. Clients define their needs, select a builder and evaluate the submitted agent. Builders configure and revise agents. Administrators oversee builder access, templates, reports and simulated transactions.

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

The client and builder needs are grounded in the [PA1 Project Proposal](../project-proposal.md#1-introduction). The alternatives are described in the [PA1 App Survey](../app-survey/app-survey.md): Project Hunter's observed screens cover a bounty marketplace, while the surveyed BuilderPack pages document actions used with HubSpot Agent Builder. This comparison describes observed product focus and AgentForge's positioning. It does not establish that either alternative lacks similar capabilities or that AgentForge performs better.

## 3. Stakeholder and User Descriptions
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

This section describes the stakeholders and direct users of AgentForge, the operating environments in which they use the platform, share hosted agents and run exported agents, their core needs, and the existing alternatives surveyed in PA1.

### 3.1 Stakeholder Summary
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

Three stakeholder groups have a direct interest in AgentForge, and each group also acts as a direct user role in the system ([PA1 Project Proposal, Section 2.1](../project-proposal.md#21-target-users)):

- **Clients:** Small businesses and shops that commission custom text-based AI agents to answer recurring customer questions, use business documents, or assist with routine inquiries. Clients provide requirements, supporting documents, a budget, and a deadline, evaluate submitted agents before payment is released, and share the approved agent with their own customers through the platform or run the agent package in their own environment.
- **Builders:** Freelancers who turn an accepted project brief into a working agent configuration through the platform's no-code forms. Builders organize agent capabilities into modular skills, maintain a personal skill library for reuse across projects, submit versioned JSON configurations, and receive payment upon client approval.
- **Administrators:** Platform staff who supervise marketplace activity. Administrators approve or block builder accounts, maintain starter configuration templates, review violation reports, inspect transaction records, and decide how funds held in the simulated escrow are handled when resolving reported issues.

In addition, **visitors**, the clients' own customers, use hosted agents through a public chat link or a website widget. Visitors are affected stakeholders and indirect users of the hosted agent. They do not register or take part in hiring, payment or project approval. Client, Builder and Admin remain the three authenticated marketplace roles.

### 3.2 User Summary
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

| User | Characteristics | Main needs |
|---|---|---|
| **Client** | Small business and shop owners without technical experience who need a custom text-based chatbot or agent grounded in their business documents. | Describe a business need in natural language, review and edit an AI-generated project brief, compare builder proposals, test the submitted agent in a knowledge-grounded chat before approving payment release, and put the approved agent in front of their customers without coding, through a shareable chat link or a website widget, or download the package to run with their own API key. |
| **Builder** | Freelancers experienced in configuring AI agents using instructions, sample answers, uploaded documents, human handoff rules, modular skills, and API actions. | Browse and filter open requests, submit priced proposals, configure and revise versioned agents from templates without coding, save and reuse skills in a personal skill library, and receive the 90% payout upon client approval. |
| **Administrator** | Platform staff responsible for overseeing builder access, starter templates, violation reports, and simulated wallet transactions. | Approve or block builders, manage available agent templates, review violation reports, decide how held escrow funds are handled when resolving reports, and inspect transaction history. |
| **Visitor** (indirect) | Customers of a client who open the client's hosted agent without an account or technical training. | Ask questions in a simple chat window on the client's website or chat page and receive answers grounded in the client's documents, or a handoff message when a person must help. |

### 3.3 User Environment
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The marketplace runs in a web browser. Desktop is the primary environment for building an agent. Clients and visitors can use the mobile layout to check a project or ask a question. The [local setup](../../../README.md#installation-and-running) uses Docker Compose for PostgreSQL with pgvector, FastAPI for the backend and React for the frontend. Section 6.4 defines the browser targets.

| User and environment | Work performed | Required resources and constraints |
|---|---|---|
| Client, primarily desktop, mobile for checking progress | Describe the need, edit and publish a brief, compare proposals, upload documents, test a submitted version, approve or request changes, and manage sharing and usage. | An account, internet access and relevant business documents. The platform supplies its AI provider key for brief generation, test chat and hosted use. Marketplace payment and usage charges use simulated credit. |
| Approved Builder, primarily desktop | Browse requests, send proposals, configure templates, skills, documents and actions, and submit versions. | An approved builder profile and access to the assigned project. The forms accept declarative configuration. No local development environment or custom code plugin is required. Previewing a draft requires the builder's own API key from an OpenAI-compatible AI provider. |
| Admin, desktop | Review builder profiles, manage templates and accounts, resolve violation reports and inspect transactions. | An administrator account provisioned by the platform. Registration cannot grant this role. Administrative access follows the permission matrix. |
| Visitor, desktop or mobile | Ask questions through one hosted agent's public chat page or embedded widget. | No marketplace account or personal AI key. The agent must be active and within its credit, usage and rate limits. A conversation token permits access only to that visitor's conversation. |
| Client choosing self-hosting | Download the approved package and run its standard runner outside AgentForge. | Python 3.10 or newer, the package's dependencies, the client's own AI provider key and internet access to the provider and any configured external APIs. No ongoing connection to AgentForge is required after download. |

For a hosted agent, the client shares the public chat URL or pastes the supplied script into a website that permits custom HTML and third-party scripts. Site policies must allow the widget script and service connections. The one-line integration does not imply compatibility with websites that prohibit embedding. The platform applies the configured allowed-origin restriction and usage limits.

The document upload contract accepts PDF, DOCX, TXT and Markdown files, with a maximum of 10 MB per file and 20 non-deleted documents per project. Uploaded documents can be processing, ready or failed. Unreadable documents must be identified as failed and cannot be used in a submitted version until replaced by successfully processed documents.

An internet connection is required for marketplace operations and AI responses. On network, provider or external-action failure, the interface must display a clear failure state without indicating that publishing, approval or payment succeeded when it did not. Business data, documents and visitor conversations remain subject to the role and ownership restrictions in Section 6.3.

### 3.4 Summary of Key Stakeholder and User Needs
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

The core needs below are derived from the [PA1 Project Proposal (Sections 2.1–2.2)](../project-proposal.md#2-target-users-and-environments) and the observed screens in the [PA1 App Survey (Sections 1.3 and 2.3)](../app-survey/app-survey.md):

1. **Client needs:** Clients without technical backgrounds need guided support to turn rough ideas into a clear, structured project brief (covering the goal, required documents, sample questions, and scope) and to set a budget and deadline before publishing, similar to the guided bounty creation form with AI quality checks and completion checklists observed in Project Hunter (App Survey Section 1.3, Figure 1.7). They also need a way to compare builder proposals, hold the agreed amount in a simulated wallet escrow with clear stage tracking (Figure 1.9), test the latest submitted agent version against their uploaded documents in a test chat (with up to two revision requests and project notes), and make the approved agent available to their customers without coding, through a hosted chat link or website widget paid per answer from the simulated wallet, with a ready-to-run package as an option for self-hosting.
2. **Builder needs:** Builders need a filterable feed of open requests showing budgets, deadlines, and deliverable summaries so they can find matching work and submit proposals, as seen in Project Hunter's marketplace feed (App Survey Section 1.3, Figure 1.8). During development, builders need starter templates (Figures 1.6 and 2.4) and structured no-code forms to configure instructions, sample answers, documents, human handoff rules, and API actions with mock responses, informed by BuilderPack's documented action cards, input-output definitions and simulated tool testing instructions (App Survey Section 2.3, Figures 2.2–2.5). Builders also need to split agents into modular skills, save those skills in a personal library for reuse in future projects, submit versioned JSON configurations, and receive payment upon approval.
3. **Administrator needs:** Administrators need administrative tools to approve or block builder accounts before builders participate in the marketplace, manage official configuration templates, review violation reports, decide the outcome of funds held in simulated escrow when a report requires intervention, and inspect simulated transaction records ([PA1 Project Proposal, Section 2.1](../project-proposal.md#21-target-users)).

### 3.5 Alternatives and Competition
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

The comparison below uses the existing [PA1 App Survey](../app-survey/app-survey.md), including its screenshots and M4's note, as historical evidence. It is not a fresh survey of current product capabilities. **Not observed** means that the surveyed evidence does not establish a feature. It does not mean the product lacks it. The AgentForge column describes how the delivered workflow addresses the same needs.

| Alternative | What the survey establishes | Limits of the evidence | Implication for AgentForge |
|---|---|---|---|
| Project Hunter | The surveyed screens show bounty posting, templates, a filterable feed, developer participation and an escrow progress tracker (Figures 1.6–1.10). | A proposal-comparison screen, integrated no-code agent editor, reusable skill library and in-browser client test chat were not observed. The survey did not complete payment release or a final delivery download. | Keep hiring and held-payment visibility, then connect the accepted brief to versioned form configuration and client testing before approval. |
| Agent.ai / BuilderPack | During the recorded survey, Agent.ai redirected to BuilderPack. Its pages describe 19 AI actions for HubSpot Agent Builder. Tools can be added on the Actions tab, and example agents chain several actions (Figures 2.2–2.5). | Prompts and inputs are supplied per use. A named, saved bundle of when-to-use rules, instructions, documents and actions reusable across agents was not observed. The HubSpot editor and execution were not accessed. A client-to-builder marketplace, proposals and escrow were not observed on the surveyed pages. | Distinguish reusable tools from AgentForge's skill bundles. Combine builder hiring, a personal skill library, acceptance testing and simulated escrow in one project. |
| Separate procurement and configuration (process alternative) | A client could arrange the work with a builder and exchange requirements, deliverables and feedback outside an integrated marketplace. This is a process alternative, not a surveyed vendor or an interview finding. | No comparative measurements of cost, speed or user satisfaction are available. | AgentForge's proposed value is one traceable flow linking the agreed brief, selected proposal, submitted version, acceptance decision and held funds. This remains a product proposition to validate. |

Other general alternatives are hiring a freelancer through a general job marketplace, building a chatbot independently with a no-code tool, or continuing to answer customers manually. These are choices to consider, not additional surveyed products: the trade-off is who handles requirements, configuration and acceptance, and whether those activities share a traceable project record. No vendor-specific cost or capability is assumed.

AgentForge's distinction is the combination of guided briefs, hiring, no-code configuration with reusable skills, knowledge-grounded acceptance testing, simulated escrow, and hosted delivery with optional self-hosting. The survey supports this positioning without proving that competitors lack the same combination or that AgentForge performs better. Hosting and visitor usage are requirements of the current product scope. Earlier survey descriptions focusing on downloads do not override that scope.

## 4. Product Overview
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M2 - Dương Văn Phước

### 4.1 Product Perspective
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

AgentForge keeps the request, agreement, submitted versions and approval in one project. The platform hosts the approved configuration. The client controls sharing and can download a copy to run independently.

In live mode, the platform uses an OpenAI-compatible provider for brief generation, client test chat and hosted answers. It embeds questions and document passages locally for retrieval. A builder previews a draft with their own provider settings. The repeatable test mode uses a fake model. Separately, preview and test chat always simulate business API actions, even when the language model is live.

### 4.2 Assumptions and Dependencies
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The vision in this document holds under the following assumptions:

1. Payments and the wallet are simulated. Users top up with demo balances, and no real payment gateway is connected. Usage charges for hosted agents are also simulated.
2. Brief generation, the test chat and hosted agents use the platform's AI provider key. Builders who preview their draft have their own API key from an OpenAI-compatible AI provider. Clients who choose to self-host the downloaded agent have their own API key from an AI provider.
3. The MVP supports only text-based agents, each configured for an individual client.

AgentForge depends on the following external components:

1. An external AI provider, which powers AI brief generation, the knowledge-grounded test chat and hosted agents, and the builder's own OpenAI-compatible provider for the draft preview.
2. A modern web browser, which clients, builders and administrators use to access the platform.
3. A Python runtime on the client's machine, only when the client self-hosts the downloaded agent package.
4. The HTTPS business APIs that builders configure as API actions, which hosted agents call when answering visitors.

The MVP does not connect a real payment gateway, accept builder-written code plugins, provide real-time project messaging, export application source code, sell ready-made agents or fine-tune models. The optional delivery package includes a standard runner, not the AgentForge application's source code. AI and external API availability are dependencies, and a human remains responsible for accepting a brief and approving a delivery.

### 4.3 Cost and Pricing
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Selecting a proposal holds the quoted amount. Approval releases 90% to the builder and records 10% as the platform fee. For a $1,500 project the builder receives $1,350 and the fee is $150. All three amounts are simulated.

After approval, a successful visitor answer costs the client **5 simulated cents by default**. Two successful answers from the public link and widget together cost 10 cents. A failed generation incurs no usage charge. The [hosted chat cases](../../test/test-cases/009-delivery.md) specify the wallet checks. The [architecture cost estimate](../../analysis-and-design/architecture.md#53-builders-own-ai-key-ai-cost-and-token-limits) explains the price assumption.

The platform supplies the provider key for live brief generation, test chat and hosted use. The builder supplies a key for draft preview. A client running the exported package uses their own provider account. Provider charges are separate from the simulated ledger.

## 5. Product Features
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Eight groups cover the marketplace and delivery workflow. Request posting and builder selection share Section 5.2 to preserve PA3 numbering. Sections 5.9 and 5.10 explain the two AI features.

| Group and use cases | Section | Decision or result |
|---|---|---|
| [002 Accounts & Profiles](../use-cases/002-accounts.md) | 5.1 | An approved builder can compete for work. |
| [003 AI-assisted Request Posting](../use-cases/003-requests.md) | 5.2, 5.9 | The client decides what to publish. |
| [004 Wallet & Escrow](../use-cases/004-wallet.md) | 5.5 | The ledger records holds, releases, refunds and usage charges. |
| [005 Proposals & Builder Selection](../use-cases/005-proposals.md) | 5.2 | One accepted quote creates one funded project. |
| [006 Agent Configuration](../use-cases/006-agents.md) | 5.3 | Each submission fixes a version for testing. |
| [007 Administration](../use-cases/007-administration.md) | 5.7 | An admin controls access and resolves reports. |
| [008 Test Chat & Approval](../use-cases/008-testchat.md) | 5.4, 5.10 | The client accepts the submission or asks for changes. |
| [009 Delivery & Reviews](../use-cases/009-delivery.md) | 5.6 | The client shares the approved version and both parties can review each other. |

### 5.1 Accounts & Profiles
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

A new user registers as a client or builder. An administrator reviews the builder profile before the builder can browse open requests and submit offers. Clients use profile details and ratings to compare offers. Admin accounts are provisioned separately.

### 5.2 Proposals & Builder Selection
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Posting a request.** The client edits the private brief, sets the title, budget and deadline, then publishes it. Publication fixes the terms builders use to estimate the work.

**Hiring a builder.** Approved builders filter requests and submit a price, delivery estimate and offer. The client compares proposals and selects one. Selection creates the project, rejects competing open proposals and holds the agreed price together. Insufficient credit leaves the request open.

### 5.3 Agent Configuration (No-code)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

The assigned builder starts with an active template or a blank draft. Forms capture instructions, sample answers, documents, handoff rules and API actions. A skill groups a name and a rule for when to use it with its own instructions, documents and actions. The builder can save a skill in a private library and import a copy into another project.

A preview uses the builder's saved provider key and mock actions. Submission checks the JSON configuration and referenced documents, then creates an immutable numbered version. Later draft edits leave the submitted version intact.

### 5.4 Test Chat & Approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The client tests the latest submission in sessions of up to 50 client messages. A request for changes records feedback in a project note and allows a new submission. The client can request changes twice per project. Approval releases the held funds and creates one active deployment tied to the approved version. Repeating the approval cannot pay the builder twice or create a second deployment.

### 5.5 Wallet & Escrow (Simulated)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients can top up a simulated wallet. Clients and builders can inspect their own transaction histories. When a client selects a builder, the platform holds the agreed payment in escrow. Client approval transfers 90% to the builder and records 10% as the platform fee. Cancellation before the first submission refunds the held amount to the client. Each answer given by a hosted agent is charged to the client's wallet. These recorded movements help clients understand the payment state, give builders a defined payment-release condition and allow administrators to inspect transactions.

### 5.6 Delivery & Reviews
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The client shares the public link or pastes a one-line widget into a website. Both use the same approved version and wallet. The Delivery page shows answers today against the daily limit, total answers and total cost with the unit price. The client can inspect conversations, restrict allowed sites, pause or resume service and rotate the share key. Rotation invalidates the old link and widget code.

For independent use, the client can download the approved configuration with its documents, search index and standard Python runner. Hosted and exported agents can call configured HTTPS actions. After approval the client and builder can each leave a rating and written review.

### 5.7 Administration
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Administrators approve or reject builder applications, block or unblock users, manage templates and inspect transactions. Either project participant can report a violation. While a report is open the normal project flow stops. An administrator can refund the client, release the funds against a submitted version, or dismiss the report and restore the previous state.

### 5.8 Workflow Diagrams
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

**Figure 5.1. From request to delivery**

```mermaid
flowchart TB
    A["Client describes a need and answers AI questions"] --> B["Client edits and publishes the brief"]
    B --> C["Builders submit proposals"]
    C --> D["Client selects one offer and funds escrow"]
    D --> E["Builder configures and submits a version"]
    E --> F{"Client tests the submission"}
    F -->|"Request changes up to twice"| E
    F -->|Approve| G["Release 90% to builder, record 10% fee and host this version"]
    G --> H["Share a public link or embed the widget"]
    G -.->|Optional| I["Download the ZIP and run with a client key"]
```

**Figure 5.2. One test-chat question**

```mermaid
flowchart TB
    A["Client asks about the submitted version"] --> B["Select a matching skill or use the base agent"]
    B --> C["Retrieve relevant passages from permitted documents"]
    C --> D{"Does the model request an available action?"}
    D -->|"Yes, up to two actions"| E["Validate parameters and return a mock result"]
    E --> D
    D -->|"No or limit reached"| F{"Does a handoff rule apply?"}
    F -->|Yes| G["Show the configured handoff message"]
    F -->|No| H["Answer from the available evidence or explain what is missing"]
    G --> I["Show the client the reply and supporting details"]
    H --> I
```

The [state machines](../../analysis-and-design/state-machines.md) also cover cancellation, revision and dispute paths.

### 5.9 AI Brief Generation
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M2 - Dương Văn Phước

The client describes a need and answers two or three clarifying questions. The draft records the agent's goal, required documents, sample questions, scope and exclusions. For example, a shop may ask for a mobile app with card payments. The brief can cover answering payment questions while listing app development and payment processing as exclusions.

If the model returns malformed JSON, the gateway requests one repair. If generation still fails, the client can retry. An offline submission shows an error promptly. Only the client can publish the brief. These cases are recorded in [TC-003-02, TC-003-07 and TC-003-10](../../test/test-cases/003-requests.md).

### 5.10 Knowledge-Grounded Test Chat (RAG)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M2 - Dương Văn Phước

A client can test the same questions listed in the brief against the submitted version. The [shared runtime](../../../src/backend/app/shared/ai/agent_core.py) selects at most one matching skill, retrieves up to eight passages and can request up to two actions. The client sees the answer, sources, skill, mock action results and any handoff. When the evidence is insufficient, the agent should acknowledge the gap or use a matching handoff rule.

In the [clinic scenario](../../test/evidence/008-testchat/agent-setup.md), the client can check a policy against the uploaded FAQ, try a booking lookup without contacting a real booking service and check how the agent handles a complaint. The [test record](../../test/test-cases/008-testchat.md) evaluates these behaviors separately.

### 5.11 Functional Requirements
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

FR-01 through FR-34 map to the [use-case coverage table](../use-cases/use-case-model.md#12-requirements-coverage). FR-35 and FR-36 retain the PA3 identifiers for builder provider settings and draft preview. Their implementation is in the [preview service](../../../src/backend/app/modules/agents/preview_service.py).

| ID | Feature section | Requirement | Required behavior |
|---|---|---|---|
| FR-01 | 5.1 | Account access | The system shall let a person register as Client or Builder, sign in, sign out and reset a password through the documented reset-token flow. Admin cannot be selected at registration. One account has one role. |
| FR-02 | 5.1 | Builder eligibility | The system shall let a builder maintain a profile with skills, experience and ratings, and let permitted users view approved builder profiles. A builder with a pending or rejected profile shall not browse the published request feed or send proposals until an admin approves the profile. |
| FR-03 | 5.1 | Resource access | The system shall enforce role and ownership checks on the server. An unrelated account shall not read a private request, project, agent configuration or wallet by supplying its identifier. |
| FR-04 | 5.2 | Publish request | The client shall review and edit a draft brief and set its title, budget and future deadline before publication. Incomplete drafts shall remain unpublished. |
| FR-05 | 5.2 | Find and propose | Approved builders shall browse and filter published requests and submit a proposal with an offer, quoted price and delivery estimate. Builders shall view their own proposals and statuses. A builder shall not submit a second proposal for the same request and may withdraw an unaccepted proposal. |
| FR-06 | 5.2 | Select builder | The system shall let the client compare proposals and builder profiles. Only the request owner shall select a submitted proposal while the request is published and the client has sufficient simulated credit. Selection shall assign the request, create one project and hold the agreed proposal price together. Other open proposals shall be rejected. |
| FR-07 | 5.2 | Protect quoted scope | A published request shall not be edited. Its owner may cancel it before assignment and create another request. Cancellation shall reject its open proposals. Failed or concurrent selection shall not create a second project or hold funds twice. |
| FR-08 | 5.3 | Configure draft | The assigned builder shall start from an active template or a blank draft and edit instructions, sample answers, project documents, handoff rules, skills and API actions through forms. The server shall reject a configuration that does not satisfy the JSON schema. |
| FR-09 | 5.3 | Reuse skills | A skill shall contain its name, when-to-use rule, instructions, documents and actions. Builders shall save and manage their own library skills and import them into a project without granting other builders access to the private library. |
| FR-10 | 5.3 | Submit version | Only the assigned builder shall submit a valid draft during development or a requested revision, with every referenced document ready. Each submission shall create a new numbered configuration whose content cannot subsequently be overwritten. |
| FR-11 | 5.4 | Test submitted version | Only the project client shall open test-chat sessions for the latest submitted version. Each session shall accept at most 50 client messages. A new submission shall close older sessions so further testing uses the new version. |
| FR-12 | 5.4 | Request revision | The project client shall request changes to a submitted version with written feedback, at most twice per project. The system shall preserve the feedback as a project note and allow the builder to submit a new version. |
| FR-13 | 5.4 | Approve delivery | Approval shall release funds and create a single active deployment pinned to the latest submitted version. Retrying approval shall neither repeat the payment nor create another deployment. |
| FR-14 | 5.4 | Coordinate asynchronously | Project members shall read and add notes for requirements clarification and revision feedback. Notes shall persist with the project. Real-time chat is outside scope. |
| FR-15 | 5.5 | Wallet visibility | Clients shall top up their own wallet with demo credit. Clients and builders shall view their own balances and transaction histories. Real money shall not be collected or transferred. |
| FR-16 | 5.5 | Hold and release | Selection shall hold the agreed proposal price from the client wallet. Approval shall allocate 90% to the builder and 10% to the platform, with the movements recorded in transaction history. |
| FR-17 | 5.5 | Cancel before submission | The project client may cancel and receive a full refund only before any version has been submitted. After a submission, cancellation shall be refused. The client can use the revision or violation-report process. |
| FR-18 | 5.5 | Charge hosted answers | A successfully delivered hosted answer shall incur the configured simulated charge in the owning client wallet. Insufficient credit shall prevent a chargeable answer. Failed answer generation shall not be recorded as a successful charged answer. |
| FR-19 | 5.6 | Host approved version | After approval, the client shall obtain a public chat URL and a one-line website widget for the approved version. Visitors shall use the agent without marketplace registration. |
| FR-20 | 5.6 | Control hosted usage | The owning client shall pause or resume the agent, set its daily message limit, replace its public key, and view usage and visitor conversations. Replaced keys shall stop working. Builders shall not gain access to visitor conversations. |
| FR-21 | 5.6 | Enforce availability | Hosted chat shall check active status, allowed origin, conversation and daily limits, and available credit before answering. Paused or unavailable agents shall display a neutral visitor message, while the client can see the actionable reason. |
| FR-22 | 5.6 | Optional package | After approval, the project client may download a ZIP containing agent.json, knowledge/, run_agent.py, requirements.txt, .env.example and README.md. It shall contain the approved configuration and use the client's own AI key rather than the platform key. |
| FR-23 | 5.6 | Review collaboration | After project approval, the client and builder shall each be able to submit a star rating and written review of their collaborator, linked to that project. Authenticated users shall view reviews through the permitted project or user profile views. |
| FR-24 | 5.7 | Manage access and templates | Admins shall approve or reject builder profiles, block or unblock user accounts, and create, edit or deactivate configuration templates. Blocked accounts shall be refused authenticated access. |
| FR-25 | 5.7 | Report violation | Either project member shall report a violation on an active project. The system shall allow at most one open report per project and hold normal project progression while the dispute is open. |
| FR-26 | 5.7 | Resolve dispute | An admin shall refund held funds, release them against an existing submission or dismiss the report and restore the previous state. A release makes the approved version available for delivery. Dismissal leaves escrow untouched. |
| FR-27 | 5.7 | Inspect transactions | Admins shall inspect platform transaction records for oversight without gaining an additional visitor-chat role. |
| FR-28 | 5.9 | Generate editable brief | The AI shall ask two or three questions and draft the goal, required documents, sample questions, scope and exclusions. Software beyond the agent belongs in exclusions. Only the client shall publish the reviewed brief. |
| FR-29 | 5.9 | Handle generation failure | The gateway shall request one repair for malformed JSON. Persistent errors, timeouts and offline submissions shall leave the request unpublished, show an error and allow the client to retry. |
| FR-30 | 5.10 | Ground and route answers | The runtime shall select a matching skill if available, use the base configuration otherwise and retrieve permitted evidence. It shall apply a matching handoff rule or acknowledge missing information when it cannot support an answer. |
| FR-31 | 5.10 | Isolate action execution | Test chat shall use configured mock responses for API actions and send no live action requests. Hosted and self-hosted agents may call the configured HTTPS actions under the outbound-call security rules. Action or provider failure shall return a clear failure or configured handoff response. |
| FR-32 | 5.1 | Maintain account | The system shall let an authenticated user view and update their own account details and change their password under the account validation and session-revocation rules. |
| FR-33 | 5.2 | Track requests | The system shall let clients list their own requests and open their details. Approved builders and administrators shall view request details only under the permission matrix. |
| FR-34 | 5.2 | Track projects | The system shall let clients and builders list and view projects in which they participate, including status and the latest submission number. Administrators shall inspect projects for oversight. |
| FR-35 | 5.3 | Manage own AI key | An approved builder shall save, replace and delete their own OpenAI-compatible provider settings (base URL, model and API key). The base URL shall use https and resolve only to public addresses. The key shall be stored encrypted and shall never be returned. Only its last four characters shall be shown. |
| FR-36 | 5.3 | Preview draft | The assigned builder shall ask questions to the current draft while the project is in progress or a revision was requested. The preview shall use the builder's saved key, never the platform's key, and shall return mock responses for API actions. Without a saved key, or when the provider rejects the key, the system shall tell the builder to fix their settings. Preview questions and answers shall not be stored. |

## 6. Non-Functional Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

The following requirements state acceptance criteria. The [test plan](../../test/test-plan.md) defines the test scope. Throughput and browser coverage require separate measurements.

### 6.1 Standards
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

- **Product format standards (agent configuration and package format):** 100% of agent configurations MUST be stored as JSON (`agent.json`) and validated against the platform's JSON schema before saving a version. Every exported delivery archive MUST be a `.zip` file containing all 6 standard items: `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, and `README.md`.
- **Project process standards (documentation and visual rules):** 100% of project deliverables MUST be written in English Markdown, include a `Performed by / Reviewed by / Edited by` attribution line directly under every `##` and `###` heading, use Mermaid for diagrams, and keep all embedded PNG screenshots under `1 MB` with a caption line below each figure ([AGENTS.md, Sections 5–6](../../../AGENTS.md#5-documentation-rules)).
- **Project process standards (version control and review workflow):** 100% of repository changes MUST be submitted through a pull request from a task branch named `<type>/AF-<id>-<short-description>`, use Conventional Commits containing the Jira key (`AF-<id>`), and receive at least 1 approving review before being merged into `main` ([AGENTS.md, Section 3](../../../AGENTS.md#3-git-workflow)).

**Verification (NFR-01 — Schema and package conformance):** Reject an invalid agent JSON before submission. Inspect an approved export for all six required items and confirm it contains the approved version.

### 6.2 Performance Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

| Boundary | Enforced limit or default |
|---|---|
| Document uploads | 10 MB per file and 20 non-deleted files per project. |
| Client test chat | 50 client messages per session. |
| Visitor chat | 50 visitor messages per conversation. The public rate limits are 10 per minute per conversation and 30 per minute per IP. |
| Hosted answers | The client sets a daily limit. The default maximum for one deployment and the default daily cap across the platform are each 1,000 answers. |
| AI provider | The default timeout is 30 seconds per provider request. A turn can involve routing, retrieval, actions and more than one model request. |

See [runtime settings](../../../src/backend/app/shared/config.py), [rate rules](../../../src/backend/app/shared/rate_limit.py) and the [API conventions](../../analysis-and-design/api-conventions.md).

**Verification (NFR-02).** Test each boundary and the first request beyond it. A failed turn must leave the answer count and charge unchanged. Report page load time, simultaneous users and end-to-end AI latency separately. The project has no verified service-level commitment for those measures.

### 6.3 Security Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M1 - Nguyễn Văn Toàn, M2 - Dương Văn Phước

- **Access.** Validate inputs and enforce the [permission matrix](../../analysis-and-design/auth-and-permissions.md) on the server. Project documents, notes and client wallet data stay private to authorized users. A builder cannot inspect hosted visitor conversations.
- **Credentials.** Keep secrets out of source control, logs, screenshots and exports. Encrypt saved builder keys and expose at most the last four characters. Reject private or local provider addresses and provider redirects. The client configures an independent key in the downloaded runner's local `.env`.
- **Configuration and actions.** Validate declarative JSON and reject builder-supplied executable code. Use mock action results in preview and test chat. For live actions, the [network client](../../../src/backend/app/shared/net.py) requires public HTTPS targets, refuses redirects and limits connection time to 5 seconds, read time to 10 seconds and the response to 5 MiB.
- **Public access.** Use an unpredictable share key with at least 128 bits of randomness. Starting a conversation requires a valid public link. Reading or continuing one also requires its matching token. Origin restrictions supplement token and rate checks. A client can pause the deployment or rotate the key to invalidate the old link.

**Verification (NFR-03).** Check blocked accounts, unrelated project users, two independent visitor tokens and a rotated key. Inspect the package for credentials. Verify that the network client refuses unsafe destinations and oversized responses.

### 6.4 Platform Requirements
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

The browser matrix below describes intended coverage. The available case records do not establish certification across every browser and operating system.

| Environment target | Browser target | Required workflows |
|---|---|---|
| Windows, macOS, Ubuntu Linux | Chrome, Firefox and Edge, in vendor-supported OS/browser combinations | Brief authoring, document management, no-code configuration and project review. |
| macOS | Safari | The same desktop workflows. |
| Android | Chrome for Android | Browsing requests, reviewing proposals, checking project status and visitor chat. |
| iOS | Safari for iOS | The same mobile workflows. |

These environments refine the desktop/mobile scope of the [PA1 Project Proposal, Section 2.2](../project-proposal.md#22-environments). Desktop remains the primary environment for full agent configuration.

- **Exported agent:** The [runner guide](../../../src/backend/app/modules/delivery/package/templates/README.md) requires Python 3.10 or newer, the supplied dependencies and a client-provided OpenAI-compatible key. The first run downloads the embedding model. Subsequent queries use the local index and contact the configured provider and any required external APIs independently of AgentForge.
- **Hosted agent sharing:** The public chat link MUST work in every browser listed above without sign-in, and the website widget MUST be added to a client website by pasting **1** `<script>` line, with **0** other code changes on that website.

**Verification (NFR-04).** Record the actual device, browser and operating system for each run. Check sharing on desktop and mobile. Start an approved export on a clean machine with the client key and the AgentForge server unavailable.

### 6.5 Other Quality Attributes
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M3 - Nguyễn Thế Phát, M2 - Dương Văn Phước

- **Reliability (Transaction and State Integrity):** The platform MUST record **0** lost, partial, or duplicated simulated wallet, escrow and hosted-usage transactions, and **100%** of project and escrow state transitions MUST be persisted atomically and remain auditable in the transaction history log.
- **Maintainability (Version Immutability and Skill Reusability):** **100%** of submitted agent configuration versions (`v1`, `v2`, ...) MUST be stored immutably and remain individually retrievable by version number, and **100%** of skills saved in a builder's personal skill library MUST be reusable in another project without re-entering the skill's instructions, "when to use" condition, documents, or API actions.
- **Testability (Mock Isolation and Automated Verification):** **100%** of configured API actions MUST support a mock response mode, **0** live HTTP calls may be sent to external third-party endpoints when running in test mode, and **100%** of feature or bug-fix pull requests MUST include new or updated automated tests that pass before merge ([AGENTS.md, Section 8](../../../AGENTS.md#8-testing)).

**Verification (NFR-05 — Integrity and maintainability):** Repeat and concurrently submit selection, approval, refund and hosted-usage requests. Reconcile balances, held funds and ledger entries and verify rollback on failure. Retrieve older version content after a revision and import a library skill into another project. Assert zero outbound action calls in mock mode.

## 7. Changes from PA3
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

- Kept the PA3 section numbers and all 36 functional IDs. Linked the eight delivered groups to their specifications and distinguished the two preview requirements from the use-case coverage table.
- Updated both workflows to show version-specific approval, the base-agent fallback, mock actions and conditional handoff. Added the Sprint 5 brief recovery and scope corrections.
- Recorded the simulated price, runtime limits and Python requirement. Separated configured limits from performance and compatibility claims.
