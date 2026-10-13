# Project Proposal - AgentForge

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Team:** AgentForge (M1-M5)
**Date:** 2026-10-13

## 1. Introduction
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Small businesses and shops may need an AI agent to answer recurring questions, use business documents, or assist with routine inquiries. However, describing these needs as clear requirements and finding a suitable person to build the agent can be difficult for clients without technical experience. Clients also need a way to check whether the delivered agent follows their requirements before the builder receives payment. Builders, in turn, need clear project briefs, a consistent configuration process, and a defined method for submitting their work and receiving feedback.

AgentForge is a web marketplace where clients hire builders to create custom AI agents. A client describes a business need, and the platform's AI asks two or three follow-up questions before generating a structured project brief. The client can edit the brief, set a budget and deadline, and publish the request. Builders browse requests and submit proposals, allowing the client to compare offers and select a builder. Once selected, the agreed amount is held in a simulated platform wallet while the builder prepares the agent.

The builder configures the agent through forms using a template, instructions, sample answers, documents, human handoff rules, and API actions. Skills group related capabilities and can be saved in a personal library for reuse in later projects. Each submitted configuration becomes a new version that the client can evaluate through a knowledge-grounded test chat. The client then approves the delivery or requests changes, with up to two revision requests. Approval releases the simulated payment and allows the client to download the agent package and run it in their own environment using their own AI provider API key.

The project aims to make requirements, testing, payment release, and delivery part of one visible workflow. Clients gain a structured way to request and evaluate an agent; builders gain reusable configuration components and a clear approval process. Administrators can supervise builder access, templates, reports, and held payments. The MVP focuses on text-based agents configured for individual clients, with simulated payments and delivery for client-side operation.

## 2. Target Users and Environments
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 2.1 Target Users
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| User group | Description | Main needs |
| :--- | :--- | :--- |
| **Client** | Small businesses and shops that need a custom text-based chatbot or agent. | Describe requirements, compare proposals, test and approve agents, and download the final package. |
| **Builder** | Freelancers who configure agents using instructions, documents, skills, and API actions. | Find requests, submit proposals, configure and revise agents, reuse skills, and receive payment. |
| **Administrator** | Platform staff who oversee marketplace activity. | Approve or block builders, manage templates, handle reports and held payments, and inspect transactions. |

**Clients** provide business requirements, supporting documents, a budget, and a deadline. They use the generated brief to communicate their needs and test the submitted agent with representative questions before approving delivery. After approval, they download the package and operate it using their own environment and API key.

**Builders** turn an accepted project brief into an agent configuration through the platform's forms. They organize capabilities into skills, submit versioned configurations, and revise them based on client feedback. Their personal skill library supports reuse across projects while each client's agent retains its own configuration.

**Administrators** oversee the marketplace and manage access for builders. They maintain available templates, review violation reports, inspect transaction records, and make decisions about funds held in the simulated escrow when a reported issue requires intervention.

### 2.2 Environments
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge is a web application accessed through desktop and mobile browsers. Desktop users can access it from Windows, macOS, or Linux, while mobile users can access it from Android or iOS; these are intended usage environments, with browser compatibility to be verified during testing. A desktop browser is suitable for detailed configuration and document handling, while a mobile browser supports access to requests, proposals, and project updates.

An internet connection is required to access the marketplace and its AI-assisted brief generation and test chat. The test chat is used to evaluate submitted configurations during the project workflow. After approval, the downloaded package runs in a client-controlled environment that supports the provided Python runtime and dependencies, with AI access configured through the client's own API key.

## 3. Key Features
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The proposed application contains the following eight functional groups.

### 3.1 Accounts & Profiles
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Users can register, log in, and select a role, while builders maintain profiles describing their skills, projects, and ratings. Builders require administrator approval before participating as approved builders, and their profiles help clients assess potential collaborators.

### 3.2 AI-assisted Request Posting
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

A client describes a need in natural language, and the AI asks two or three follow-up questions before generating a structured brief covering the goal, required documents, sample questions, and scope. The client reviews and edits the brief, adds a budget and deadline, and publishes the request so builders have a clearer basis for their proposals.

### 3.3 Proposals & Builder Selection
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Builders browse and filter published requests, then submit proposals describing their offer and quoted price. Clients compare proposals and builder profiles before selecting a builder, helping both parties establish the intended work before configuration begins.

### 3.4 Agent Configuration (no-code)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Builders choose a template and configure instructions, sample answers, uploaded documents, human handoff rules, and API actions with a mock response mode through forms. They can divide an agent into skills, each containing a name, a description of when to use it, and its own instructions, documents, and actions, then save skills in a personal library for reuse across projects. The configuration is stored as JSON, each submission creates a new version, and relevant skills are loaded when needed to support focused responses and reusable development.

### 3.5 Test Chat & Approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients test the latest submitted version within a message limit through a knowledge-grounded chat that selects the relevant skill, retrieves information from uploaded client documents, and can trigger human handoff or configured API actions, including mock responses. They approve the result or request changes, with up to two revision requests, so they can evaluate whether the agent meets the brief before payment is released. Project notes provide a place for feedback and coordination during this process.

### 3.6 Wallet & Escrow (simulated)
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Users have simulated wallets with demo top-ups, and the platform holds the agreed payment when a client selects a builder. Upon approval, 90% is transferred to the builder and 10% is recorded as the platform fee; cancellation before submission refunds the held amount to the client. Transaction history makes these simulated movements visible to users and administrators.

### 3.7 Delivery & Reviews
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

After approval, the client downloads a ZIP package containing `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, and `README.md`, which provides the configuration, supporting documents, standard runtime, dependencies, and setup guidance. The client supplies their own AI provider API key to run the delivered agent, while both parties can submit star ratings and written reviews to inform future marketplace decisions.

### 3.8 Administration
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 -  Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Administrators approve or block builders, manage the templates available for configuration, and review reports of violations. They inspect transaction records and decide how held payments are handled when resolving reported issues, supporting oversight of the marketplace workflow.

## 4. AI Feature
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

<!-- Guidance:
     - Describe the AI feature(s) of the platform itself (not only the agents being sold),
       e.g. turning a client's description into a project brief, test question generation, agent
       quality evaluation, smart builder matching.
     - Explain: the problem it solves, inputs and outputs, how users interact with it,
       the model / approach planned, and limitations or risks (cost, privacy, hallucination).
     - A Mermaid diagram of the AI flow is encouraged. -->
