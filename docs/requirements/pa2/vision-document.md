# AgentForge Vision Document

<!-- PA2-2026, part B. Initial draft. It is revised in PA3-2026 after TA feedback.
Write in English, in Markdown. Put the "Performed by" line directly under every heading, and fill in only names the team gives.
Section 5 numbering is fixed: 5.1-5.7 non-AI features, 5.8 workflow diagrams, 5.9-5.10 AI features. Do not renumber without M1. -->

## 1. Introduction

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-34. Purpose of this document and references (PA1 proposal, PA1 app survey, PA2 assignment). -->

### 1.1 Purpose

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- TODO: write the purpose of this document. -->

### 1.2 References

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- TODO: list the references. -->

## 2. Positioning

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 2.1 Problem Statement

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-35. Use the table format: the problem of / affects / the impact of which is / a successful solution would be. -->

### 2.2 Product Position Statement

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-35. Use the table format: For / Who / The product name / That / Unlike / Our product. -->

## 3. Stakeholder and User Descriptions

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-36. Stakeholder summary, user summary, user environment, key needs, alternatives and competition (reference the PA1 app survey). -->

### 3.1 Stakeholder Summary

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 3.2 User Summary

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 3.3 User Environment

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 3.4 Summary of Key Stakeholder and User Needs

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 3.5 Alternatives and Competition

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

## 4. Product Overview

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-37. Product perspective, assumptions and dependencies. -->

### 4.1 Product Perspective

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

AgentForge is an independent web marketplace and is not part of a larger system. It connects clients who need a custom AI agent with builders who configure that agent through no-code forms, and it gives administrators the tools to supervise the marketplace. The platform calls an external AI provider for brief generation and for the test chat, and it handles payments through its own simulated wallet. AgentForge does not run the client's agent; the agent is downloaded and runs in the client's own environment.

### 4.2 Assumptions and Dependencies

> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: _

The vision in this document holds under the following assumptions:

1. Payments and the wallet are simulated. Users top up with demo balances, and no real payment gateway is connected.
2. Clients have their own API key from an AI provider, which they use to run the downloaded agent.
3. The MVP supports only text-based agents, each configured for an individual client.

AgentForge depends on the following external components:

1. An external AI provider, which powers AI brief generation and the knowledge-grounded test chat.
2. A modern web browser, which clients, builders and administrators use to access the platform.
3. A Python runtime on the client's machine, which runs the downloaded agent package.

## 5. Product Features

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- Each feature gets one paragraph of 3-5 sentences: what it does, why it is needed, who benefits. Do not write bare lists of feature names. -->

### 5.1 Accounts & Profiles

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.2 Proposals & Builder Selection

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). Non-AI part only: reviewing the brief, setting budget and deadline, publishing. The AI brief is in 5.9. -->

### 5.3 Agent Configuration (No-code)

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.4 Test Chat & Approval

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). Non-AI part only. The knowledge-grounded RAG chat is in 5.10. -->

### 5.5 Wallet & Escrow (Simulated)

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.6 Delivery & Reviews

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.7 Administration

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-38 (M2). -->

### 5.8 Workflow Diagrams

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-40 (M3). 1-2 Mermaid diagrams of the main user workflows. -->

### 5.9 AI Brief Generation

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-39 (M4). AI feature 1 of 2. -->

### 5.10 Knowledge-Grounded Test Chat (RAG)

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-39 (M4). AI feature 2 of 2. -->

## 6. Non-Functional Requirements

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- AF-41 (M3). Quantify where possible, for example "page load time < 2 seconds". Security must match AGENTS.md section 4. -->

### 6.1 Standards

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 6.2 Performance Requirements

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 6.3 Security Requirements

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 6.4 Platform Requirements

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

### 6.5 Other Quality Attributes

> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _
