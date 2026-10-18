# AgentForge Vision Document

<!-- PA2-2026, part B. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the "Performed by" line directly under every heading, and fill in only names the team gives.
Section 5 numbering is fixed: 5.1-5.7 non-AI features, 5.8 workflow diagrams, 5.9-5.10 AI features. Do not renumber without M1. -->

## 1. Introduction
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- AF-34. Purpose of this document and references (PA1 proposal, PA1 app survey, PA2 assignment). -->

### 1.1 Purpose
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- TODO: write the purpose of this document. -->

### 1.2 References
> Performed by: _ | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: _

<!-- TODO: list the references. -->

## 2. Positioning
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge serves clients who need a custom text-based AI agent and administrators who take responsibility for configuring and delivering it. The positioning below follows the revised two-role model: Client and Admin. Agent creation is an administrator responsibility, and there is no separate Builder user role or competitive builder-selection step.

<!-- AF-35. Scope basis: the task owner's 18 October 2026 instruction following
     the team meeting supersedes the three-role marketplace model in earlier
     documents. Client needs come from PA1 proposal Sections 1 and 2.1;
     competitor descriptions come from PA1 app-survey Sections 1 and 2.
     Other sections are maintained by their assigned task owners. -->

### 2.1 Problem Statement
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Item | Description |
|---|---|
| The problem of | Turning a business need into clear requirements and checking whether a custom AI agent meets them is difficult for clients without technical experience. |
| affects | Small businesses and shops that need a custom text-based AI agent. |
| the impact of which is | Unclear requirements make it difficult for clients and administrators to agree on whether a delivered agent satisfies the request. |
| a successful solution would be | A guided request-to-delivery workflow in which administrators configure the agent and clients test it against the agreed brief before approving delivery. |

### 2.2 Product Position Statement
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Item | Description |
|---|---|
| For | Small businesses and shops that need a custom text-based AI agent. |
| Who | Need assistance specifying their requirements and evaluating the delivered agent. |
| The product name | AgentForge, a web platform for requesting and receiving custom AI agents. |
| That | Connects an AI-assisted brief, administrator configuration, client testing and approval, and package delivery in one project workflow. |
| Unlike | The surveyed Project Hunter bounty marketplace and BuilderPack's catalog of actions for HubSpot Agent Builder. |
| Our product | Uses a two-role Client-Admin service workflow in which administrators configure and revise agents, while clients evaluate and approve them for download without selecting an external builder. |

The client problem is grounded in the [PA1 Project Proposal](../project-proposal.md#1-introduction). The alternatives are described in the [PA1 App Survey](../app-survey/app-survey.md): Project Hunter's observed screens cover a bounty marketplace, while the surveyed BuilderPack pages document actions used with HubSpot Agent Builder. This comparison describes observed product focus and AgentForge's planned positioning; it does not establish that either alternative lacks similar capabilities or that AgentForge performs better.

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
