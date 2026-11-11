# PA3 Changes Compared with PA2

<!-- One shared Changes.md per PA3 submission. Add each revised document to this file;
do not create separate per-document change logs. AF-59 covers only the Vision Document. -->

## Vision Document — AF-59
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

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
| 5.1 Accounts & Profiles | General registration, profiles and approval description. | Add FR-01–FR-03 for role selection, approval-gated participation and server-enforced resource access. |
| 5.2 Proposals & Builder Selection | Publication and proposal comparison described at a high level. | Add FR-04–FR-07 for publication prerequisites, proposal uniqueness/withdrawal, sufficient credit, atomic selection and cancellation of published requests. |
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
| 6.4 Platform Requirements | Browser and OS lists could be read as requiring every browser on every desktop OS. | Separate Safari/macOS from the other desktop combinations and specify mobile pairs; retain existing version targets while requiring evidence of the pairs actually tested. |
| Attribution lines | Original section authors and reviewers. | Preserve original Performed by names and record M2 as editor of changed sections; retain M1 as reviewer. |

The unchanged positioning, product perspective, success-path diagrams and original quality thresholds are retained. The PA2 files remain unchanged so that the comparison can be reviewed directly. Other PA3 document owners must add their actual changes to this same file before submission; this entry does not assert that the Project Plan or other deliverables have been revised.
