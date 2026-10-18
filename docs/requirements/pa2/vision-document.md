# AgentForge Vision Document

<!-- PA2-2026, part B. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the "Performed by" line directly under every heading, and fill in only names the team gives.
Section 5 numbering is fixed: 5.1-5.7 non-AI features, 5.8 workflow diagrams, 5.9-5.10 AI features. Do not renumber without M1. -->

## 1. Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 1.1 Purpose
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

This document is the Vision Document for AgentForge in Project Assignment 2 (PA2-2026). It restates and formalises the product vision so that all subsequent analysis, design and implementation work in the sprint shares the same understanding of what the product is, who it serves and what it must deliver.

AgentForge is a web marketplace where clients hire builders to create custom AI agents. The platform connects three actors — clients, builders and administrators — in one visible workflow: a client describes a business need, the platform's AI generates a structured project brief, builders submit proposals, the client selects a builder and deposits payment into a simulated wallet, the builder configures the agent through forms, the client test-chats and approves or requests changes, and finally payment is released and the agent package is delivered for the client to run in their own environment.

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
| a successful solution would be | A marketplace that supports structured briefs, builder selection and client testing before approval releases the held payment and enables package delivery. |

### 2.2 Product Position Statement
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Item | Description |
|---|---|
| For | Small businesses and shops that need a custom text-based AI agent. |
| Who | Need help specifying their requirements, hiring a builder and evaluating an agent before approving payment release. |
| The product name | AgentForge, a web marketplace for commissioning custom AI agents. |
| That | Connects AI-assisted request posting, proposals and builder selection, no-code configuration, client testing and approved package delivery in one project workflow. |
| Unlike | The surveyed Project Hunter bounty marketplace and BuilderPack's catalog of actions for HubSpot Agent Builder. |
| Our product | Combines hiring with versioned no-code configuration and reusable skills, client test chat before simulated escrow release, and approved agent packages that clients run with their own API key. |

The client and builder needs are grounded in the [PA1 Project Proposal](../project-proposal.md#1-introduction). The alternatives are described in the [PA1 App Survey](../app-survey/app-survey.md): Project Hunter's observed screens cover a bounty marketplace, while the surveyed BuilderPack pages document actions used with HubSpot Agent Builder. This comparison describes observed product focus and AgentForge's planned positioning; it does not establish that either alternative lacks similar capabilities or that AgentForge performs better.

## 3. Stakeholder and User Descriptions
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-36. Stakeholder summary, user summary, user environment, key needs, alternatives and competition (reference the PA1 app survey). -->

### 3.1 Stakeholder Summary
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 3.2 User Summary
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 3.3 User Environment
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 3.4 Summary of Key Stakeholder and User Needs
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 3.5 Alternatives and Competition
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

## 4. Product Overview
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-37. Product perspective, assumptions and dependencies. -->

### 4.1 Product Perspective
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

AgentForge is an independent web marketplace and is not part of a larger system. It connects clients who need a custom AI agent with builders who configure that agent through no-code forms, and it gives administrators the tools to supervise the marketplace. The platform calls an external AI provider for brief generation and for the test chat, and it handles payments through its own simulated wallet. AgentForge does not run the client's agent; the agent is downloaded and runs in the client's own environment.

### 4.2 Assumptions and Dependencies
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

The vision in this document holds under the following assumptions:

1. Payments and the wallet are simulated. Users top up with demo balances, and no real payment gateway is connected.
2. Clients have their own API key from an AI provider, which they use to run the downloaded agent.
3. The MVP supports only text-based agents, each configured for an individual client.

AgentForge depends on the following external components:

1. An external AI provider, which powers AI brief generation and the knowledge-grounded test chat.
2. A modern web browser, which clients, builders and administrators use to access the platform.
3. A Python runtime on the client's machine, which runs the downloaded agent package.

## 5. Product Features
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- Each feature gets one paragraph of 3-5 sentences: what it does, why it is needed, who benefits. Do not write bare lists of feature names. -->

### 5.1 Accounts & Profiles
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.2 Proposals & Builder Selection
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). Non-AI part only: reviewing the brief, setting budget and deadline, publishing. The AI brief is in 5.9. -->

### 5.3 Agent Configuration (No-code)
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.4 Test Chat & Approval
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). Non-AI part only. The knowledge-grounded RAG chat is in 5.10. -->

### 5.5 Wallet & Escrow (Simulated)
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.6 Delivery & Reviews
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.7 Administration
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.8 Workflow Diagrams
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-40 (M3). 1-2 Mermaid diagrams of the main user workflows. -->

### 5.9 AI Brief Generation
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-39 (M4). AI feature 1 of 2. -->

AI brief generation turns a client's rough, free-form description of a need into a structured project brief. Before drafting, the AI asks the client two or three follow-up questions about missing or unclear points, then produces a brief that covers the goal of the agent, the documents it needs, sample questions it should answer, and its scope. This feature is needed because many clients cannot write clear technical requirements, while builders need a clear brief before they can estimate the work and send a proposal. Clients benefit from guided request writing and keep full control, since they can edit the brief, set a budget and deadline, and then publish it; builders benefit because every request arrives in the same clear structure.

### 5.10 Knowledge-Grounded Test Chat (RAG)
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-39 (M4). AI feature 2 of 2. -->

The knowledge-grounded test chat lets a client talk to the latest submitted version of an agent, within the project's message limit, before approving it. For each question, the AI selects the skill whose "when to use" description matches the question, searches the documents the client uploaded for relevant passages, and writes an answer grounded in those passages; it can also trigger the builder's human handoff rules and API actions, which return mock responses during testing. This feature is needed because a client cannot judge an agent by reading its configuration, and payment should only be released after the client has seen the agent answer realistic questions correctly. Clients benefit because they can check answers against their own documents before approval, and builders benefit from concrete feedback before they submit a revision.

## 6. Non-Functional Requirements
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-41 (M3). Quantify where possible, for example "page load time < 2 seconds". Security must match AGENTS.md section 4. -->

### 6.1 Standards
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 6.2 Performance Requirements
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 6.3 Security Requirements
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 6.4 Platform Requirements
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

### 6.5 Other Quality Attributes
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _
