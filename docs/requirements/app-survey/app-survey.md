# App Survey

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Team:** AgentForge (M1-M5)
**Date:** 2026-10-15

<!-- Guidance:
     - This survey covers two apps related to AgentForge: Project Hunter (AI agent hiring
       marketplace) and Agent.ai (no-code agent builder).
     - Store screenshots in ./screenshots/project-hunter/ and ./screenshots/agent-ai/.
     - File names are lowercase with hyphens and a numbered prefix, e.g. 01-homepage.png.
     - Every screenshot must have a caption line directly below the image. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/10/2026 | Nguyễn Văn Toàn | chore: set up repository skeleton and documentation templates (AF-1) |
| 1.1 | 10/10/2026 | Nguyễn Văn Toàn | docs: add image folders and screenshot guidelines (AF-1) |
| 1.2 | 10/10/2026 | Nguyễn Văn Toàn | docs: add member onboarding guides and M1 review rules (AF-1) |
| 1.3 | 13/10/2026 | Nguyễn Thế Phát | docs: add Project Hunter screenshots and captions (AF-14) |
| 1.4 | 12/10/2026 | Nguyễn Minh Quân | docs: add Agent.ai (BuilderPack) screenshots and captions (AF-15) |
| 1.5 | 15/10/2026 | Dương Văn Phước | docs: add app survey comparison (AF-17) |
| 1.6 | 15/10/2026 | Nguyễn Thế Phát | docs: add UI/UX patterns to adopt in app survey (AF-18) |
| 1.7 | 15/10/2026 | Dương Văn Phước | docs: address app survey review feedback (AF-17) |
| 1.8 | 15/10/2026 | Dương Văn Phước | docs: incorporate M4 Agent.ai survey note (AF-17) |
| 1.9 | 17/10/2026 | Nguyễn Văn Toàn | docs: complete PA1 deliverables and submission package (AF-23) |

## 1. Project Hunter
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

### 1.1 Overview
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Project Hunter is an AI agent hiring marketplace where businesses commission custom AI agents through bounties and developers compete to deliver them. The homepage presents the platform as a place to commission agents, showing metrics of 500+ agents built and $500K+ bounties paid, a three-step engagement model and an interactive cost calculator for businesses and developers (Figure 1.1).

The product targets two groups: businesses that need a custom agent, and AI builders who want to earn rewards for delivering one (Figures 1.3, 1.10). The survey covered the web version only. The surveyed pages do not state the business model or fee structure, and a web search on 17 October 2026 did not identify the product, so this section does not describe them. Mobile apps were not checked.

### 1.2 Key Features
> Performed by: M3 - Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Accounts and roles.** Users sign in with Google OAuth or email and choose a role, Hunter or Poster, in a configuration wizard. The dashboard then shows aggregate bounty metrics, quick actions and a community activity feed (Figures 1.2, 1.3).

**Industries and templates.** The industries catalog groups agent solutions across nine verticals, and each industry page lists example use cases and pre-priced bounties. The template library adds category filters and complexity badges, with reward ranges from $500 to $3,000 (Figures 1.4 to 1.6).

**Bounty posting.** The creation form guides a client through deliverables, ownership terms and the reward amount. An AI Quality Check assistant, a completion tracker and an authoring checklist help the client write a complete request (Figure 1.7).

**Marketplace feed.** The feed lists active bounties with reward badges, sorting by newest, top paying or ending soon, and counters for applicant activity. This lets hunters find work that matches their skills (Figure 1.8).

**Bounty detail and escrow.** Each bounty page combines technical specifications with an escrow milestone tracker (Funded, In Progress, Under Review, Releasing, Released) and a dropzone for submitting agent code and evaluation results (Figure 1.9).

**Developer portal and leaderboard.** The developer page explains compensation models and sample integration code for frameworks such as LangChain and OpenAI (Figure 1.10). The leaderboard ranks hunters by tier, XP, wins, earnings and activity streaks, which gives builders a reputation signal (Figure 1.11).

### 1.3 Screenshots
> Performed by: Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Thế Phát

![Project Hunter landing page](screenshots/project-hunter/01-homepage.png)

*Figure 1.1: Project Hunter landing page - The homepage presents the core value proposition for commissioning custom AI agents, highlighting key platform metrics (500+ agents built, $500K+ bounties paid), a three-step engagement model, and an interactive cost calculator for businesses and developers.*

![Project Hunter authentication page](screenshots/project-hunter/02-sign-in.png)

*Figure 1.2: Project Hunter authentication page - The sign-in interface offers Google OAuth and email-based authentication options alongside account creation toggles for clients and developers.*

![Project Hunter user dashboard](screenshots/project-hunter/03-dashboard.png)

*Figure 1.3: Project Hunter user dashboard - The authenticated portal features a role configuration wizard (Hunter vs. Poster), aggregate bounty metrics, an empty state for unpublished projects, quick action shortcuts, and a real-time community activity feed.*

![Project Hunter industries catalog](screenshots/project-hunter/04-industries.png)

*Figure 1.4: Project Hunter industries catalog - The page groups specialized AI agent solutions across nine industry verticals, displaying capability tags for each sector and providing a pathway to commission tailored bounties.*

![Project Hunter industry detail view](screenshots/project-hunter/05-industry-detail.png)

*Figure 1.5: Project Hunter industry detail view - The real estate sector page showcases concrete operational metrics, domain-specific agent use cases (such as lead qualification and property matching), and pre-priced example bounties ready for deployment.*

![Project Hunter templates library](screenshots/project-hunter/06-bounty-templates.png)

*Figure 1.6: Project Hunter templates library - The catalog organizes pre-configured bounty templates with category filters and complexity badges (beginner to advanced), detailing expected reward ranges ($500–$3,000) and delivery timeframes.*

![Project Hunter bounty creation form](screenshots/project-hunter/07-post-bounty.png)

*Figure 1.7: Project Hunter bounty creation form - The authoring interface guides clients through specifying deliverables, ownership terms, and reward amounts, supported by an AI Quality Check assistant, a real-time completion tracker, and authoring checklists.*

![Project Hunter marketplace feed](screenshots/project-hunter/08-bounty-feed.png)

*Figure 1.8: Project Hunter marketplace feed - The browse view displays active AI bounties with reward badges, sorting controls (newest, top paying, ending soon), applicant activity counters, and summary deliverable requirements.*

![Project Hunter bounty detail and escrow view](screenshots/project-hunter/09-bounty-detail-escrow.png)

*Figure 1.9: Project Hunter bounty detail and escrow view - The project page combines detailed technical specifications with an Escrow Protection milestone tracker (Funded, In Progress, Under Review, Releasing, Released) and a file submission dropzone for agent code and evaluation results.*

![Project Hunter developer portal](screenshots/project-hunter/10-for-developers.png)

*Figure 1.10: Project Hunter developer portal - The recruitment page outlines compensation models and reputation incentives for AI builders, featuring sample Python integration code for frameworks like LangChain and OpenAI.*

![Project Hunter leaderboard](screenshots/project-hunter/11-leaderboard.png)

*Figure 1.11: Project Hunter leaderboard - The ranking table displays top bounty hunters categorized by tier levels (Legend, Master, Expert), tracking total XP, win counts, aggregate earnings, and consecutive activity streaks.*

The following screens could not be accessed: simulated escrow dispute arbitration and live payment checkout confirmation. These screens require an active financial dispute between a client and a hunter or a completed credit card transaction.

## 2. Agent.ai (now BuilderPack)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

### 2.1 Overview
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Agent.ai, the no-code agent builder named in the original plan, redirected to BuilderPack during the survey on 12 October 2026. BuilderPack is a pack of 19 AI actions for HubSpot Agent Builder. Installing it adds all 19 actions to one HubSpot portal through a HubSpot OAuth connection, and the portal needs a HubSpot Professional or Enterprise plan (Figures 2.1, 2.5, 2.6).

The product targets HubSpot customers who want AI steps and agents that work on CRM data. The surveyed pages do not state pricing beyond the HubSpot plan requirement. A web search on 17 October 2026 returned a HubSpot Marketplace listing called "builder.org actions" with 18 actions, which does not match the 19 actions shown in the survey, so this survey does not rely on it. The surveyed pages are at builderpack.com.

### 2.2 Key Features
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

**Action catalog.** The Actions page lists every action as a card with a name, a one-line description and a tag such as "Get data". The actions fall into four groups: Company research (3), Social & web intelligence (11), Content generation (2) and Utilities (3). Each action can also be used as a tool in Agent Builder (Figure 2.2).

**Action configuration.** An action's detail page shows a usage example and its inputs, such as the full prompt and the language model to use. Each input can be a typed value, a CRM property token or the output of an earlier step (Figure 2.3).

**Example agents.** The use cases page shows example agents for sales research, marketing intelligence and content creation. Each example lists the actions it is built on, which shows how several actions can be chained (Figure 2.4).

**Setup and testing.** The setup guide explains that BuilderPack runs as a step in a HubSpot workflow or as a tool on an agent's Actions tab. Agents run from the Agent Inbox or chat, while the editor's test mode only simulates the tools (Figure 2.5).

### 2.3 Screenshots
> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

At the time of the survey (12 October 2026), agent.ai redirects to builderpack.com, so the screenshots below show BuilderPack.

![BuilderPack home page](screenshots/agent-ai/01-homepage.png)

*Figure 2.1: BuilderPack home page - The page presents BuilderPack as a pack of AI actions for HubSpot Agent Builder, with an "Install in HubSpot" button and a diagram of actions connected to "Your agent". A note under the button says the pack has 19 actions in 4 groups, installs through one HubSpot OAuth connection and needs a HubSpot Professional or Enterprise portal.*

![BuilderPack actions catalog](screenshots/agent-ai/02-action-catalog.png)

*Figure 2.2: BuilderPack actions catalog - The Actions page lists every action as a card with its name, a one-line description and a tag such as "Get data", grouped into Company research (3 actions), Social & web intelligence (11), Content generation (2) and Utilities (3). The page states that every action doubles as an agent tool in HubSpot Agent Builder.*

![BuilderPack action detail](screenshots/agent-ai/03-action-detail.png)

*Figure 2.3: BuilderPack action detail - Clicking the Generate Content card opens its detail page, which shows a usage example, the inputs it needs ("instructions" as the full prompt and "llm_engine" to choose a language model) and what it returns. Each input can be a typed value, a CRM property token or the output of an earlier step.*

![BuilderPack use cases](screenshots/agent-ai/04-use-cases.png)

*Figure 2.4: BuilderPack use cases - The Use cases page shows example agents that can be built in Agent Builder, grouped under Sales research, Marketing intelligence and Create. Each card describes the job the agent does and lists the actions it is "Built on", and the page ends with an "Install in HubSpot" button.*

![BuilderPack setup guide](screenshots/agent-ai/05-setup-guide.png)

*Figure 2.5: BuilderPack setup guide - The guide explains that BuilderPack works as a step in a HubSpot workflow and as a tool on an agent in Agent Builder, and that a HubSpot Professional or Enterprise plan is required. On an agent, the builder adds BuilderPack tools on the Actions tab and runs the agent from the Agent Inbox or chat, while the editor's test mode only simulates the tools.*

![BuilderPack install page](screenshots/agent-ai/06-install.png)

*Figure 2.6: BuilderPack install page - Clicking "Install in HubSpot" opens this page, which explains that installing adds all 19 actions to one HubSpot portal and that the next step hands the user to HubSpot to pick a portal and approve the scopes. The survey stops here because this step requires a HubSpot Professional or Enterprise portal.*

The following screens could not be accessed: running an agent, creating an agent, configuring an agent (prompt and tools), adding knowledge or data, test-running an agent while building it, and a builder profile. These screens are inside HubSpot Agent Builder, which requires a HubSpot Professional or Enterprise portal (Figure 2.5, Figure 2.6), and the BuilderPack pages surveyed show no sign-in, account area or builder profile.

## 3. Comparison
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The comparison uses the screenshots and captions in Sections 1 and 2. The Agent.ai column refers to the BuilderPack pages recorded in Section 2; its HubSpot setup instructions were documented, but the agent editor and execution were not accessed. **Not observed** means that the supplied survey does not establish the feature, rather than that the product lacks it. AgentForge entries describe planned scope, not implemented or tested functionality: clients hire builders, builders configure agents through forms with reusable skills, clients test and approve submissions before simulated payment is released, and approved packages are downloaded for client-side use. The English [Project Proposal, Section 3](../project-proposal.md#3-key-features) describes the eight functional groups.

M4's survey note (Nguyễn Minh Quân) confirms that Agent.ai redirects to BuilderPack, a pack of 19 AI actions for HubSpot Agent Builder. Each action can be added to any agent as a tool on the Actions tab (Figures 2.2, 2.5), and example agents chain several actions (Figure 2.4). Prompts and inputs are supplied per use (Figure 2.3). A named capability bundling a "when to use" rule, instructions, documents and actions for reuse across agents was **Not observed**; neither was a saved, reusable bundle of instructions and knowledge. The comparison therefore distinguishes reusable actions from AgentForge's planned skills and personal skill library.

| Feature / Criterion | Project Hunter | Agent.ai | AgentForge |
|---|---|---|---|
| 1. Main purpose | Marketplace for commissioning agents through bounties (Figure 1.1). | AI actions for HubSpot workflows and Agent Builder, as documented in the surveyed pages (Figures 2.1, 2.5). | Marketplace connecting clients with builders for custom agents, from request to approved delivery. |
| 2. Accounts and roles | Sign-in and Hunter/Poster role selection are visible (Figures 1.2-1.3). | Installation uses HubSpot portal authorization; a separate account area or builder profile was Not observed (Figure 2.6). | Client, Builder and Admin roles; builder profiles and admin approval of builders. |
| 3. Discovery and starting points | Industry examples, bounty templates and searchable bounty listings (Figures 1.4-1.6, 1.8). | Categorized action catalog and example agents listing their component actions (Figures 2.2, 2.4). | Builders browse and filter client requests, then configure agents from templates. |
| 4. Request definition and AI assistance | Posting form includes success criteria, reward and deadline, with AI Writer and AI Quality Check controls; generated results were Not observed (Figure 1.7). | Generate Content has documented prompt inputs and text output; a client project-brief workflow was Not observed (Figure 2.3). | AI asks 2-3 follow-up questions and generates an editable brief with goals, required documents, sample questions and scope; client sets budget and deadline. |
| 5. Proposals and builder selection | Bounty participation and submission controls are visible; a proposal-comparison screen was Not observed (Figures 1.8-1.9). | Hiring, proposals and client selection of a builder were Not observed in Section 2. | Builders submit proposals; clients compare them and select a builder. |
| 6. Agent configuration and versions | Developer page describes building with a chosen framework and submitting work; an integrated no-code editor was Not observed (Figures 1.9-1.10). | Action inputs and adding tools in HubSpot Agent Builder are documented; the editor and version history were Not observed (Figures 2.3, 2.5). | Standard forms configure instructions, sample answers, documents, handoff rules and API actions with mock responses; JSON configuration has a new version per submission. |
| 7. Skills and reusable modules | Bounty templates are visible; reusable agent skills and a personal skill library were Not observed (Figure 1.6). | Actions can be added as tools to any agent and chained in example agents (Figures 2.2, 2.4-2.5). Prompts and inputs are supplied per use (Figure 2.3); a named, reusable bundle of when-to-use rules, instructions, documents and actions, or a personal skill library, was Not observed (M4's note). | Named skills include when-to-use conditions, instructions, documents and actions; builders save them in a personal library for reuse across projects. |
| 8. Knowledge-grounded responses | Developer code example includes document loading; an integrated document-upload and RAG test-chat flow was Not observed (Figure 1.10). | Knowledge upload and knowledge-grounded execution were Not observed; the survey could not access the builder (Section 2). | Test chat selects the relevant skill and retrieves information from uploaded client documents before answering; handoff and API actions can be triggered. |
| 9. Testing, review and revisions | Submission form and Under Review stage are visible; an embedded client test chat was Not observed (Figure 1.9). | Setup guide distinguishes simulated tool tests from execution in Agent Inbox or chat; these flows were Not observed during the survey (Figure 2.5). | Clients test-chat with the latest version under a message limit, then approve or request up to two revisions; project notes support feedback. |
| 10. Payment and escrow | Escrow tracker states that funds are held until approval; checkout and payment release were Not observed during the survey (Figure 1.9 and Section 1 access limitations). | Marketplace payment and escrow were Not observed in Section 2. | Simulated wallet holds funds when a builder is selected; approval releases 90% to the builder and 10% as the platform fee; cancellation before submission refunds the client. |
| 11. Delivery and use after approval | Work-upload fields are visible; a completed client download was Not observed (Figure 1.9). | Installation adds actions to a HubSpot portal; the guide requires Professional or Enterprise. A self-contained agent download was Not observed (Figures 2.5-2.6). | Client downloads an approved ZIP with configuration, knowledge files, the standard runner, dependencies and setup instructions, and runs it using their own API key. |
| 12. Reputation and feedback | Leaderboard displays XP, wins, earnings and streaks; the dashboard shows a review activity item (Figures 1.3, 1.11). | Builder ratings and client reviews were Not observed in Section 2. | Builder profiles show skills, projects and ratings; clients and builders exchange star ratings and written reviews. |

### 3.1 Common Features
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Both surveys show ways to connect business needs with concrete agent capabilities. Project Hunter groups examples by industry and offers bounty templates with descriptions and expected deliverables (Figures 1.4-1.6). BuilderPack groups actions by purpose and presents example agents that chain several actions (Figures 2.2, 2.4), as confirmed in M4's note. These organized starting points help users identify relevant tasks and understand what they need to specify. AgentForge plans to support this through request discovery and templates for agent configuration.

Both products also provide guidance for turning an idea into work. Project Hunter's posting form separates the description, success criteria, reward and deadline, while its developer page explains building and submitting a solution (Figures 1.7, 1.10). BuilderPack's action documentation explains inputs and outputs, and its setup guide explains how to attach tools to an agent (Figures 2.3, 2.5). Clear task descriptions, reusable starting points and setup guidance are therefore shared characteristics supported by the survey. The evidence does not establish a shared hiring, payment or approval workflow: those stages are visible in Project Hunter's marketplace, while the surveyed BuilderPack pages focus on actions used within HubSpot.

### 3.2 What Our App Does Differently or Better
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge's planned distinction is to connect hiring, configuration, acceptance and delivery in one project workflow. Project Hunter's developer page describes building with a chosen framework and then submitting work, suggesting development outside the marketplace; an integrated configuration editor was not observed (Figures 1.9-1.10). The surveyed BuilderPack pages document tools for HubSpot Agent Builder, but do not show a client-to-builder hiring workflow (Figures 2.2-2.6). AgentForge combines proposals and builder selection with configuration forms on a standard framework. Its AI-generated brief establishes goals, sample questions and scope before builders propose work.

Builders can save named skills with instructions, documents, actions and conditions for use in a personal library. Test chat loads the relevant skill and retrieves client documents. M4's note confirms that BuilderPack tools can be reused across agents and chained (Figures 2.2, 2.4-2.5). Prompts and inputs are supplied per use; a saved bundle of instructions and knowledge was Not observed (Figure 2.3).

Clients test the latest submitted version before approving the release of held funds, with up to two revision requests. The wallet and escrow are simulated, and funds are held when the client selects a builder. Approval enables delivery of a ZIP containing the configuration, knowledge files and standard runner for use with the client's own API key. This planned combination is intended to make acceptance and handover clearer; the survey does not demonstrate superior performance or prove that either competitor lacks comparable features beyond the observed screens.

### 3.3 UI/UX Patterns We Will Adopt
> Performed by: Nguyễn Thế Phát | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Thế Phát

| Pattern | Source | Why we adopt it | AgentForge screen |
|---|---|---|---|
| **Role Switcher & Onboarding Dashboard** | Project Hunter (Figure 1.2, Figure 1.3) | Separating role selection at sign-up and providing a role-aware dashboard with empty states and quick-action shortcuts helps users immediately see their next step as a Client or a Builder. | Sign-Up, Role Selection & User Dashboard (Group 1: Accounts & Profiles) |
| **AI-Assisted Request Form with Completion Checklist** | Project Hunter (Figure 1.7) | Combining structured deliverable fields with an inline AI assistant and a completion checklist guides non-technical clients to turn rough descriptions into a clear project brief with budget and deadline settings. | AI-Assisted Request Posting Form (Group 2: AI-assisted Request Posting) |
| **Filterable Request Cards with Budget & Proposal Badges** | Project Hunter (Figure 1.8) | Displaying open requests as scannable cards with budget badges, deadline sorting controls, proposal counters, and deliverable summaries lets builders filter matching jobs and submit proposals quickly. | Open Request Feed & Proposal Comparison View (Group 3: Proposals & Builder Selection) |
| **Categorized Template Cards with Complexity Badges** | Project Hunter (Figure 1.6); Agent.ai / BuilderPack (Figure 2.4) | Presenting starter templates with category filters, complexity indicators, and listed capabilities ("Built on" tags) enables builders to initialize a no-code agent configuration quickly and helps admins manage platform templates. | Agent Template Picker & Admin Template Manager (Group 4: Agent Configuration; Group 8: Administration) |
| **Tagged Capability Cards for Modular Skills** | Agent.ai / BuilderPack (Figure 2.2) | Organizing capabilities as compact cards with a clear name, a one-line "when to use" description, and category tags allows builders to split an agent into modular skills and reuse saved skills from their personal skill library across projects. | Agent Skill Manager & Personal Skill Library (Group 4: Agent Configuration) |
| **Structured Action Input-Output Inspector** | Agent.ai / BuilderPack (Figure 2.3) | Defining each capability through explicit input fields, usage examples, and expected outputs makes it straightforward for builders to configure instructions, sample answers, uploaded documents, human handoff rules, and HTTPS API actions via forms. | Skill & API Action Configuration Form (Group 4: Agent Configuration) |
| **Simulated Tool Test Mode & Step-by-Step Setup Guide** | Agent.ai / BuilderPack (Figure 2.5) | Explaining how tools run in a simulated editor test mode alongside a step-by-step setup guide supports our knowledge-grounded RAG test chat (with mock API responses) and guides clients when running the downloaded `.zip` agent package with their own `.env` key. | Knowledge-Grounded Test Chat Panel & Agent Package Download View (Group 5: Test Chat & Approval; Group 7: Delivery & Reviews) |
| **Multi-Stage Escrow Status Tracker & Submission Panel** | Project Hunter (Figure 1.9) | Pairing a visual stage tracker (*Funded → In Progress → Under Review → Released*) with a structured delivery panel gives both parties clear visibility into simulated wallet escrow deposits, versioned JSON submissions, revision requests, and the 90%/10% payout split. | Project Workspace, Escrow Status & Version Delivery Panel (Group 5: Test Chat & Approval; Group 6: Wallet & Escrow) |

Together, these eight patterns shape a unified, no-code workflow across AgentForge. Clients move smoothly from guided AI brief generation to transparent proposal comparison and simulated wallet escrow tracking, using familiar marketplace cards and stage indicators inspired by Project Hunter. Meanwhile, builders configure modular agents using structured templates, tagged skill cards, a reusable personal skill library, and form-based API action schemas adapted from BuilderPack. Before final payout and ZIP package download, both parties verify behavior through a knowledge-grounded test chat panel with simulated API responses and asynchronous revision notes, keeping the interface approachable for non-technical clients and efficient for builders.
