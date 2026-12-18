# AgentForge PA3 Changes.md

**Course:** CS300 - CSC13002 - Introduction to Software Engineering  
**Project Assignment:** PA3-2026

This document lists every change made to the PA2 Project Plan and Vision Document during the PA3 revision, one section per revised document. Each change states what the PA2 version said, what the PA3 version says, and why.

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 10/11/2026 | Bế Trọng Cường | docs: add PA3 Changes.md comparing PA2 plan and vision revisions (AF-61) |
| 1.1 | 10/11/2026 | Bế Trọng Cường | docs: fill Section A of PA3 Changes.md with the Project Plan diff, mark Section B pending AF-59 (AF-61) |
| 1.2 | 11/11/2026 | Dương Văn Phước | docs: detail PA3 vision requirements (AF-59) |
| 1.3 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |
| 1.4 | 14/11/2026 | Bế Trọng Cường | docs: align Sprint 3 dates and progress with records (AF-71) |

## Section A: Changes to the Project Plan
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

The PA2 Project Plan (`docs/requirements/pa2/project-plan.md`) was revised into the PA3 Project Plan (`docs/requirements/pa3/project-plan.md`) by AF-60. The changes below compare the PA3 file to the PA2 file section by section.

### A.1 Introduction
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Header comment.** The PA2 comment ("Initial draft. It is revised in PA3-2026 after TA feedback.") is replaced by a `Project Assignment: PA3-2026` line and a comment saying the file is revised from `docs/requirements/pa2/project-plan.md` and that every change is listed in this `Changes.md`.
- **Revision statement.** The closing sentence of the Introduction changed from "The initial PA2 plan will be revised in PA3 after teaching-assistant feedback." to a statement that this is the second version, revised in PA3. The team revised it **without waiting for TA feedback on PA2**; the revision records the real Sprint 2 and Sprint 3 dates and tasks, the work already built, the risks met in Sprint 3, and the updated plan for Sprints 4 and 5.
- **Sign-off.** The `Edited by` line now lists M2 - Dương Văn Phước **and** M1 - Nguyễn Văn Toàn.

### A.2 Project Overview
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Goals (2.1), Scope (2.2), Assumptions (2.4).** Content is unchanged from PA2.
- **Deliverables (2.3).** The PA2 paragraph that described PA2 deliverables and said "The plan and vision will be revised in PA3" is replaced by a per-assignment list of deliverables: what PA2 delivered, what PA3 delivers (this revised plan, the detailed Vision Document, `Changes.md`, the use-case diagrams, one use-case specification with UI prototype screenshots per use case, Administration implemented with Spec Kit, and a narrated video demo), what PA4 and PA5 will deliver, and the note that every submission contains the Markdown sources, PDFs and Git history. The `Edited by` line now also lists M1 - Nguyễn Văn Toàn.

### A.3 Project Organization
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Risk Management (3.2).** The introductory sentence changed from "The team has identified four risks." to a statement that the team keeps a list of risks, that the **first four were identified in PA2**, and that the **last four were met or found during Sprint 3** and are added in this revision.
- **Four new risks added:**
  1. A sprint is much shorter than planned (the Jira schedule allocated four days, 08/11–11/11/2026, for 19 tasks).
  2. A functional group depends on services of other groups (Administration 007 depends on 002–006).
  3. Several members work on one module at the same time and their pull requests conflict (three members build 007 in parallel through four Jira tasks).
  4. The PA5 demo requires every feature to be built with Spec Kit, but 002–006 were built before PA3 without it (marked `TODO: M1 to confirm`).

### A.4 Project Plan (Process, Sprint Tasks, Schedule, Build Plan)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: Nguyễn Văn Toàn | Edited by: _

- **Process (4.1).** Each Jira task now also has **a reviewer and a start date** (not only owner, due date and status), and every pull request is reviewed by another member **before M1 merges it**. A new paragraph explains that, **from PA3 onwards, functional groups are implemented with the Spec Kit workflow** (`/speckit-specify`, `/speckit-plan`, `/speckit-tasks` in `src/specs/<feature>/`), that the task list is split into phases matching the implementation Jira tasks, and that the design documents in `docs/analysis-and-design/` stay fixed during implementation.
- **Sprint Tasks (4.2).** The PA2 section "Sprint 2 Tasks" is renamed **"Sprint Tasks"** and now lists two tables: the unchanged Sprint 2 (PA2) table and a **new Sprint 3 (PA3) table** (AF-54 to AF-72) with owner, start date and due date, ordered by priority and keyed to the PA3 assignment sections.
- **Schedule (4.3).**
  - Sprint 2 is now **Closed** (was "Active").
  - Sprint 3 is corrected from the planned 24/10–07/11/2026 to the Jira schedule **08/11–11/11/2026**, with a recorded submission deadline of 11/11/2026. The Project Plan lists the meeting dates separately, including Planning on 05/11 and Review on 14/11.
  - Sprints 4 and 5 no longer show planned end dates; they show **`TODO: set when PA4/PA5 is released`** because the assignments give a duration but no deadline.
  - A new paragraph records that **between Sprint 2 and Sprint 3 (25/10–07/11/2026) the team built the platform foundation and features 002–006 without Spec Kit**, so that 007 could depend on them.
  - The per-sprint deliverable table is rewritten and gains a **"Before Sprint 3 (done)"** row listing the built features. The Sprint 3/4/5 descriptions are updated: Sprint 3 = revise the plan and vision, use-case diagrams and specs with UI prototypes, Spec Kit for 007 and its video, Build 2; Sprint 4 = C4 and deployment diagrams, Spec Kit for 008/009, Build 3; Sprint 5 = test plan/cases and bug report, release build, reflective report.
- **Build Plan (4.4).** A build is redefined as **a state of `main`** containing finished functional groups, tagged in GitHub and tested by a member who did not write the features; builds now run on the local Docker setup in `docs/analysis-and-design/dev-setup.md`. The PA2 note "Build 1 contains only Accounts & Profiles and Request Posting" is replaced by an explanation that, because 002–006 were built between Sprint 2 and Sprint 3, **Build 1 contains five functional groups** and later builds are renumbered. The build table gains a **Status** column and lists the actual merges/PRs that make up each build (Build 1 = foundation + 002–006, built, `TODO: tag build-1`; Build 2 = +007 on 11/11; Build 3 = +008/009; Release build = fixes).

## Section B: Changes to the Vision Document
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The revised document is [vision-document.md](vision-document.md). The comparison baseline is [the PA2 Vision Document](../pa2/vision-document.md). This revision does not use or claim to address TA feedback. It details the existing scope and reconciles the vision with the available analysis and design baseline; it does not add a functional group or a third AI feature. Requirements and quality figures are targets, not evidence of implementation or successful testing.

| Revised section | PA2 baseline | PA3 revision and reason |
|---|---|---|
| Header; 1.1 Purpose | PA2 initial submission, with a comment anticipating TA feedback. | Identify the PA3 second submission, state that no TA feedback is used, distinguish requirements from achieved results, and link this shared change record. |
| 1.2 References | Product, survey, management and repository guidance. | Add the PA3 assignment and analysis/design references used to detail permissions, states, data limits and errors. |
| 3.1 Stakeholders | Visitors were described as indirect users rather than a stakeholder group. | Recognize affected visitors as stakeholders without introducing a fourth authenticated marketplace role. |
| 3.3 User Environment | General desktop/mobile, hosted use and optional package description. | Add a role/task/resource matrix, embedding restrictions, provider/network dependencies, upload formats and processing states, and failure expectations. Keep browser and runtime versions as testable compatibility targets. |
| 3.4 User Needs | BuilderPack tool test mode discussed alongside observed UI patterns. | Clarify that action definitions and simulated tests come from documented instructions, preserving the survey's access limitation. |
| 3.5 Alternatives and Competition | Long vendor descriptions and a combined positioning statement. | Replace with an evidence-bounded comparison, distinguish observed screens from inaccessible flows, preserve M4's Not observed conclusion for reusable skill bundles, and add a clearly identified separate-procurement process alternative. No new vendor survey or performance advantage is claimed. |
| 4.2 Assumptions and Dependencies | Simulated payments, external AI, browser and optional Python runtime. | State the existing out-of-scope boundaries and distinguish the standard export runner from application source-code export; retain human confirmation of briefs and acceptance. |
| 5.1 Accounts & Profiles | General registration, profiles and approval description. | Add FR-01–FR-03 and FR-32 for role selection, approval-gated participation and server-enforced resource access. |
| 5.2 Proposals & Builder Selection | Publication and proposal comparison described at a high level. | Add FR-04–FR-07 and FR-33–FR-34 for publication prerequisites, proposal uniqueness/withdrawal, sufficient credit, atomic selection and cancellation of published requests. |
| 5.3 Agent Configuration | Form configuration, skills and versions. | Add FR-08–FR-10 for assigned-builder ownership, schema validation, library privacy, ready documents and immutable submitted configuration. |
| 5.4 Test Chat & Approval | Latest-version test chat, two revisions and notes. | Add FR-11–FR-14 for client-only sessions, client-message counting, superseded sessions, written revision feedback and approval effects. |
| 5.5 Wallet & Escrow | Hold, 90/10 release, refund and usage charges. | Add FR-15–FR-18 for client demo top-ups, own-account visibility, cancellation only before any submission, and charging successful hosted answers. |
| 5.6 Delivery & Reviews | Hosted sharing, controls, optional ZIP and mutual reviews. | Add FR-19–FR-23 for approved-version delivery, visitor isolation, availability checks, key rotation, client-key exports and post-approval reviews. |
| 5.7 Administration | Builder/template/report/transaction oversight. | Add FR-24–FR-27 for account blocking, one open violation report, guarded release/refund/dismiss outcomes and oversight permissions. |
| 5.8 Workflow Diagrams | Success-path marketplace and RAG diagrams. | Retain both diagrams and fixed numbering, and link alternative paths to the detailed requirements and state machines. |
| 5.9–5.10 AI Features | Brief generation and knowledge-grounded chat descriptions. | Add FR-28–FR-31 for explicit client publication, generation failure, document-grounded skill routing and mock/live action separation. Retain exactly two AI features. |
| 6 Non-Functional Requirements | Quantified quality requirements without explicit verification guidance. | Identify the figures as acceptance targets, define when a page is considered loaded, and add NFR-01–NFR-05 verification methods covering format, load, boundary limits, security, environments, integrity, immutability and mock isolation. |
| 6.2 Performance Requirements | Upload count per agent and undifferentiated message limits. | Align the document count with the design's 20 non-deleted project documents and specify 50 client messages per test session and 50 visitor messages per public conversation. |
| 6.3 Security Requirements | Secret handling, validation, action safety and public access. | Make project ownership and visitor-conversation privacy explicit; clarify that allowed-origin checks supplement authentication and abuse controls, and require a conversation token for existing conversation access rather than for initial metadata and conversation creation. |
| 6.4 Platform Requirements | Browser and OS lists could be read as requiring every browser on every desktop OS. | Separate Safari/macOS from the other desktop combinations and specify mobile pairs; replace unconfirmed numeric version targets with confirmation TODOs and require evidence of the pairs actually tested. |
| 5.11 Functional Requirements | No consolidated requirement register. | Centralize FR-01–FR-34 with their feature-section references so AF-62 can trace every agreed use case. |
| 3.3 Demo environment | General web access. | Add the 1440 px UI board reference, phone layout and local Docker Compose demo environment from the design baseline. |
| 4.1, 4.2, 4.3 AI provider and cost | The AI provider was described only as "an external AI provider"; no section stated how the platform earns revenue or who pays for each AI call. | 4.1 states that the platform runs no language model of its own and calls DeepSeek V4.1 Flash through OpenCode Go via an OpenAI-compatible gateway, with local embeddings. 4.2 adds the builder's own provider key. New 4.3 Cost and Pricing states the two revenue sources (10% fee and per-answer hosted charge), who pays for each AI call, that templates are written by administrators, and the limits on the platform key. Added after lecturer feedback that these points were missing. |
| 3.3, 5.3, 5.11, 6.3 Builder preview | Builders could not try their draft; only the client's test chat called the agent. | 5.3 adds the builder preview on the builder's own key; FR-35 (manage own AI key) and FR-36 (preview draft) are added; 3.3 notes the key in the builder environment; 6.3 adds the rules for user-supplied AI keys. Design: ADR-011 in architecture.md. |
| Attribution lines | Original section authors and reviewers. | Preserve original authors and editors, append M2 to edited sections, and retain M1 as reviewer. |

The positioning, product perspective and success-path diagrams are retained. Unsupported PA2 performance and compatibility numbers are replaced by explicit TODOs; design-defined document, chat, rate, timeout and security limits remain normative. The PA2 files remain unchanged so that the comparison can be reviewed directly. Section A remains the Project Plan change record authored by M5; it is preserved verbatim by AF-59.
