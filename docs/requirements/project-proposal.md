# Project Proposal - AgentForge

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA1-2026
**Team:** AgentForge (M1-M5)
**Date:** 2026-10-13

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/10/2026 | Nguyễn Văn Toàn | chore: set up repository skeleton and documentation templates (AF-1) |
| 1.1 | 10/10/2026 | Nguyễn Văn Toàn | docs: add member onboarding guides and M1 review rules (AF-1) |
| 1.2 | 13/10/2026 | Dương Văn Phước | docs: add project proposal introduction, target users and key features (AF-13) |
| 1.3 | 13/10/2026 | Dương Văn Phước | docs: standardize proposal date and English spelling (AF-13) |
| 1.4 | 15/10/2026 | Nguyễn Minh Quân | docs: add AI feature section to project proposal (AF-19) |
| 1.5 | 15/10/2026 | Nguyễn Minh Quân | docs: address M1 review on AI feature section (AF-19) |
| 1.6 | 17/10/2026 | Nguyễn Văn Toàn | docs: complete PA1 deliverables and submission package (AF-23) |

## 1. Introduction
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Small businesses and shops may need an AI agent to answer recurring questions, use business documents, or assist with routine inquiries. However, describing these needs as clear requirements and finding a suitable person to build the agent can be difficult for clients without technical experience. Clients also need a way to check whether the delivered agent follows their requirements before the builder receives payment. Builders, in turn, need clear project briefs, a consistent configuration process, and a defined method for submitting their work and receiving feedback.

AgentForge is a web marketplace where clients hire builders to create custom AI agents. A client describes a business need, and the platform's AI asks two or three follow-up questions before generating a structured project brief. The client can edit the brief, set a budget and deadline, and publish the request. Builders browse requests and submit proposals, allowing the client to compare offers and select a builder. Once selected, the agreed amount is held in a simulated platform wallet while the builder prepares the agent.

The builder configures the agent through forms using a template, instructions, sample answers, documents, human handoff rules, and API actions. Skills group related capabilities and can be saved in a personal library for reuse in later projects. Each submitted configuration becomes a new version that the client can evaluate through a knowledge-grounded test chat. The client then approves the delivery or requests changes, with up to two revision requests. Approval releases the simulated payment and allows the client to download the agent package and run it in their own environment using their own AI provider API key.

The project aims to make requirements, testing, payment release, and delivery part of one visible workflow. Clients gain a structured way to request and evaluate an agent; builders gain reusable configuration components and a clear approval process. Administrators can supervise builder access, templates, reports, and held payments. The MVP focuses on text-based agents configured for individual clients, with simulated payments and delivery for client-side operation.

## 2. Target Users and Environments
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

### 2.1 Target Users
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| User group | Description | Main needs |
| :--- | :--- | :--- |
| **Client** | Small businesses and shops that need a custom text-based chatbot or agent. | Describe requirements, compare proposals, test and approve agents, and download the final package. |
| **Builder** | Freelancers who configure agents using instructions, documents, skills, and API actions. | Find requests, submit proposals, configure and revise agents, reuse skills, and receive payment. |
| **Administrator** | Platform staff who oversee marketplace activity. | Approve or block builders, manage templates, handle reports and held payments, and inspect transactions. |

**Clients** provide business requirements, supporting documents, a budget, and a deadline. They use the generated brief to communicate their needs and test the submitted agent with representative questions before approving delivery. After approval, they download the package and operate it using their own environment and API key.

**Builders** turn an accepted project brief into an agent configuration through the platform's forms. They organize capabilities into skills, submit versioned configurations, and revise them based on client feedback. Their personal skill library supports reuse across projects while each client's agent retains its own configuration.

**Administrators** oversee the marketplace and manage access for builders. They maintain available templates, review violation reports, inspect transaction records, and make decisions about funds held in the simulated escrow when a reported issue requires intervention.

### 2.2 Environments
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AgentForge is a web application accessed through desktop and mobile browsers. Desktop users can access it from Windows, macOS, or Linux, while mobile users can access it from Android or iOS; these are intended usage environments, with browser compatibility to be verified during testing. A desktop browser is suitable for detailed configuration and document handling, while a mobile browser supports access to requests, proposals, and project updates.

An internet connection is required to access the marketplace and its AI-assisted brief generation and test chat. The test chat is used to evaluate submitted configurations during the project workflow. After approval, the downloaded package runs in a client-controlled environment that supports the provided Python runtime and dependencies, with AI access configured through the client's own API key.

## 3. Key Features
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The proposed application contains the following eight functional groups.

### 3.1 Accounts & Profiles
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Users can register, log in, and select a role, while builders maintain profiles describing their skills, projects, and ratings. Builders require administrator approval before participating as approved builders, and their profiles help clients assess potential collaborators.

### 3.2 AI-assisted Request Posting
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

A client describes a need in natural language, and the AI asks two or three follow-up questions before generating a structured brief covering the goal, required documents, sample questions, and scope. The client reviews and edits the brief, adds a budget and deadline, and publishes the request so builders have a clearer basis for their proposals.

### 3.3 Proposals & Builder Selection
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Builders browse and filter published requests, then submit proposals describing their offer and quoted price. Clients compare proposals and builder profiles before selecting a builder, helping both parties establish the intended work before configuration begins.

### 3.4 Agent Configuration (no-code)
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Builders choose a template and configure instructions, sample answers, uploaded documents, human handoff rules, and API actions with a mock response mode through forms. They can divide an agent into skills, each containing a name, a description of when to use it, and its own instructions, documents, and actions, then save skills in a personal library for reuse across projects. The configuration is stored as JSON, each submission creates a new version, and relevant skills are loaded when needed to support focused responses and reusable development.

### 3.5 Test Chat & Approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Clients test the latest submitted version within a message limit through a knowledge-grounded chat that selects the relevant skill, retrieves information from uploaded client documents, and can trigger human handoff or configured API actions, including mock responses. They approve the result or request changes, with up to two revision requests, so they can evaluate whether the agent meets the brief before payment is released. Project notes provide a place for feedback and coordination during this process.

### 3.6 Wallet & Escrow (simulated)
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Users have simulated wallets with demo top-ups, and the platform holds the agreed payment when a client selects a builder. Upon approval, 90% is transferred to the builder and 10% is recorded as the platform fee; cancellation before submission refunds the held amount to the client. Transaction history makes these simulated movements visible to users and administrators.

### 3.7 Delivery & Reviews
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

After approval, the client downloads a ZIP package containing `agent.json`, `knowledge/`, `run_agent.py`, `requirements.txt`, `.env.example`, and `README.md`, which provides the configuration, supporting documents, standard runtime, dependencies, and setup guidance. The client supplies their own AI provider API key to run the delivered agent, while both parties can submit star ratings and written reviews to inform future marketplace decisions.

### 3.8 Administration
> Performed by: M2 - Dương Văn Phước | Reviewed by: Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Administrators approve or block builders, manage the templates available for configuration, and review reports of violations. They inspect transaction records and decide how held payments are handled when resolving reported issues, supporting oversight of the marketplace workflow.

## 4. AI Feature
> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

AgentForge has two AI features built into the platform itself. AI brief generation helps clients turn a rough idea into a clear request, and the knowledge-grounded test chat lets clients check a submitted agent before they approve it. Both features use an AI model to understand natural language and produce new content, rather than matching fixed keywords.

### 4.1 AI Brief Generation
> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

**What it does.** AI brief generation turns a client's free-form description of a need into a clear, structured project brief. The client writes in their own words, for example what their customers usually ask and which documents they already have. The AI first asks two or three follow-up questions about missing or unclear points, then produces a brief with four parts: the goal of the agent, the documents it needs, sample questions it should answer, and its scope.

**Who benefits.** Clients benefit because they do not need technical knowledge to write a good request. The follow-up questions guide them, and they can edit the brief before publishing it with a budget and deadline. Builders benefit because every request arrives in the same structure, which makes it easier to understand the work, estimate the effort and write accurate proposals.

**How it works.** The platform sends the client's description to an AI model together with instructions that define the brief structure. The model identifies which parts of the brief are missing or ambiguous and generates follow-up questions for those parts only. After the client answers, the model combines the original description and the answers into a draft brief in the defined structure. The draft is shown in an editable form, so the client keeps full control of the final text.

**Why it is real AI value.** This feature does not suggest keywords or fill in a fixed template. The AI must understand an unstructured description, decide what information is still missing, ask questions that fit that specific request, and write new content such as sample questions for the agent. This gives clients a better starting point and gives builders clearer requests to respond to.

### 4.2 Knowledge-Grounded Test Chat
> Performed by: Nguyễn Minh Quân | Reviewed by: Nguyễn Văn Toàn | Edited by: Nguyễn Minh Quân

**What it does.** The knowledge-grounded test chat lets a client talk to the latest submitted version of an agent, within the project's message limit, before approving it. For each question, the agent selects the skill that matches the question, searches the documents the client uploaded for relevant passages, and only then writes an answer based on those passages. The agent can also trigger the human handoff rules and API actions that the builder configured. API actions return their mock responses, so no real external system is changed during testing.

**Who benefits.** Clients can check with their own questions whether the agent answers correctly from their documents before payment is released. Builders see how their skills, handoff rules and actions behave and can fix problems before submitting a new version.

**How it works.** When the client sends a question, an AI model compares it with the name and "when to use" description of each skill and loads only the matching skill's instructions, documents and actions. If no skill matches, the agent answers with its general instructions, sample answers and documents. The platform then searches the client's documents by meaning (semantic search) rather than by exact words, and retrieves the passages most relevant to the question. The model receives the agent's instructions, the selected skill and the retrieved passages, and writes an answer grounded in them. If a handoff rule applies, the agent shows the handoff message; if an API action applies, the model incorporates the action's mock response into the grounded answer. Figure 4.1 shows this flow.

**Why it is real AI value.** Keyword matching cannot pick the right capability for a question that can be phrased in many ways, and it cannot write a new answer from several document passages. Here the AI understands the meaning of the question, chooses a skill, finds the relevant knowledge and composes a response. As a result, the client tests the real behaviour of the agent instead of only reading its configuration.

```mermaid
flowchart TD
    A["Client sends a test question"] --> B["AI model compares the question with each skill's name and 'when to use' description"]
    B --> C{"Matching skill?"}
    C -- "Yes" --> D["Load that skill's instructions, documents and actions"]
    C -- "No" --> E["Use the agent's general instructions"]
    D --> F["Retrieve relevant passages from the client's uploaded documents"]
    E --> F
    F --> G{"Handoff rule or API action applies?"}
    G -- "Handoff" --> H["Show the handoff message"]
    G -- "API action" --> I["Use the action's mock response"]
    G -- "Neither" --> J["Generate an answer grounded in the retrieved passages"]
    I --> J
    H --> K["Client reads the reply and continues testing"]
    J --> K
```

*Figure 4.1: Flow of one test chat question, from skill selection and document retrieval to human handoff, mock API actions and the grounded answer.*
