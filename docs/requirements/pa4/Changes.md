# AgentForge PA4 Changes

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA4-2026

This report compares the PA3 documents at commit `2d7108a` with `main` at commit `e1d8d19` (28 November 2026). The 008 and 009 use-case specifications were aligned with the implemented test chat and delivery features. The architecture and data model were also revised for exported packages, hosted-answer cost and token usage.

The PA3 feedback states that grading takes each team member’s commit count into account and that the demo video must cover every implemented feature. In response, each member committed their own work on the branch of their Jira task, and the PA4 demo video covers every implemented feature.

Sections 1 and 2 cover the two revised use-case specifications and 51 changed PNG prototypes (21 for 008 and 30 for 009). Sections 3 to 7 cover five existing design and setup documents revised alongside those features. Section 8 records the change to the existing team onboarding index. The separate [PA4 software architecture document](../../analysis-and-design/software-architecture.md) was introduced in this sprint.

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 28/11/2026 | Bế Trọng Cường | docs: record PA4 requirement changes and TA feedback (AF-86) |
| 1.1 | 28/11/2026 | Bế Trọng Cường | docs: clarify PA4 feedback and change scope (AF-86) |
| 1.2 | 28/11/2026 | Bế Trọng Cường | docs: clarify the assessed PA3 feedback (AF-86) |
| 1.3 | 28/11/2026 | Bế Trọng Cường | docs: complete the PA4 document change record (AF-86) |
| 1.4 | 28/11/2026 | Nguyễn Văn Toàn | docs: record the team response to PA3 feedback (AF-86) |

## 1. [008 Test Chat and Approval](../use-cases/008-testchat.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Section | Change | Reason |
|---|---|---|
| UC-008-01, basic and alternative flows A1-A4 | Named the session buttons; described open and closed sessions, read-only states, the missing-version and invalid-project states, and exact question validation messages. | Match the test chat page and API responses. |
| UC-008-01, answer and error flows A10-A18 | Specified the skill key and handoff note shown with answers; clarified provider error and timeout messages, rate-limit retry information, full-session and closed-session screens, and the builder's restricted view. | Match visible states and permissions. |
| UC-008-01, new flows A19-A20 and requirements | Added automatic session creation for a first question and the final session lock and recheck before an AI answer is saved. | Describe first-question behavior and prevent saving to a closed or full session. |
| UC-008-02 | Added the approval success message, the specific invalid-state error and the builder's `FORBIDDEN` response. | Match approval feedback and access control. |
| UC-008-03 | Added field-level feedback validation and the disabled "No changes left" state with its revision-limit error. | Match the change-request form and two-request limit. |
| UC-008-04 | Clarified where users can find project notes on the test chat page and added field-level validation and the administrator's `FORBIDDEN` response for writing notes. | Match the notes interface and permissions. |
| Prototypes for UC-008-01 to UC-008-04 | Updated 20 existing PNGs, mostly with running-app screenshots; added `uc-008-02-06-delivery-after-approval.png`, revised captions and version/count examples, and identified the states still represented by design-board images. | Align the visual examples with the flows and disclose their source. |
| Traceability | Replaced test-plan TODOs with paths to the 008 backend and frontend automated tests and the related delivery approval test. | Point readers to the implemented verification artifacts. |

## 2. [009 Delivery and Reviews](../use-cases/009-delivery.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Section | Change | Reason |
|---|---|---|
| UC-009-01 | Described the Delivery header, controls, usage, settings, conversations and review area; added copy confirmations, a clipboard-failure flow, issue and unavailable-page messages, and the builder's restricted API response. Specified the one-line widget script. | Match the Delivery page and sharing behavior. |
| UC-009-02 | Named the Live/Paused badges and Pause/Resume buttons. | Match deployment controls shown to the client. |
| UC-009-03 | Located Deployment settings, specified one origin per line and the widget-only restriction, capped the daily answer limit at the configured platform maximum, and added save and validation messages. | Match settings validation and distinguish the widget from the public link. |
| UC-009-04 | Added the Rotate share key confirmation, disabled button during submission and cancellation flow. | Explain when the old link and widget stop working. |
| UC-009-05 | Specified the three usage cards and the conversation rows, filter, pagination, empty state and message panel; distinguished API fields from fields shown on the page. | Match the usage and conversation view. |
| UC-009-06, basic flow | Deferred conversation creation until the first question, restored previous messages from local storage, rechecked mutable state before charging, recorded token counts and showed one source note per document. | Match the public chat and charging flow. |
| UC-009-06, alternatives A1-A8 | Clarified missing-key, unavailable-agent and disallowed-widget-origin messages; stale conversation recovery; input validation; rate limiting; the 50-message state; and status or allowed-origin changes during a chat. | Describe visitor-facing failure states. |
| UC-009-06, alternatives A13-A19 and requirements | Clarified blocked live-action requests, the handoff note, preserved questions after AI errors, the final recheck for key/status/origin/limits/balance changes, and network-failure recovery. Updated payment locking, local token storage and outbound-call rules. | Cover concurrency, billing and safe action behavior. |
| UC-009-07 | Specified the package name and approved-version contents, that the ZIP is built on request, and the missing-approval, builder and download-error states. | Match the package endpoint and Delivery UI. |
| UC-009-08 | Changed the review controls to Write a review and Submit review; specified the saved-review display, client-to-builder rating update and validation, duplicate and pre-approval states. | Match the review form and rating behavior. |
| UC-009-09 | Clarified profile rating text, ten reviews per profile page, empty state and newest-first project review list. | Match the builder profile and project review presentation. |
| Prototypes for UC-009-01 to UC-009-09 | Updated 28 existing PNGs, mostly with running-app screenshots; added `uc-009-06-02-public-link.png` and `uc-009-06-a4-returning-customer.png`, revised captions and numbering, and identified the states still represented by design-board images. | Align figures with the flows and disclose their source. |
| Traceability | Replaced test-plan TODOs with paths to the 009 backend, frontend, widget and network tests. | Point readers to the implemented verification artifacts. |

## 3. [Architecture](../../analysis-and-design/architecture.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Section | Change | Reason |
|---|---|---|
| 5.2, exported package | Added `protocol.py` and `json_output.py` to the assembled runner and replaced the `uv.lock` version claim with Python 3.10-compatible pinned package versions. | Describe the package produced by the implementation. |
| 5.3, editor attribution and AI cost | Credited M1 as editor and linked the hosted-answer price claim to a new cost estimate. The estimate records default price, cited model rates, input/output assumptions, typical and worst cases, price-to-cost ratios and daily spending. | Explain the basis for the default hosted-answer price. |
| 5.3, measurement follow-up | Added an AF-79 TODO to record provider token usage and measure 20-30 live hosted answers. | Keep the estimate distinct from measured usage. |

## 4. [Data Model](../../analysis-and-design/data-model.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

| Section | Change | Reason |
|---|---|---|
| 2.4, `visitor_messages` ER diagram | Added integer `prompt_tokens` and `completion_tokens` fields. | Represent usage needed to measure hosted-answer model cost. |
| 3.7, `visitor_messages` description | Defined both fields as nullable sums across all model calls for an `AGENT` answer, with null when the provider reports no usage, and linked the architecture cost estimate. | Make the recorded usage interpretable. |
| 2.4 and 3.7, editor attribution | Added M4 - Nguyễn Minh Quân to the editor lines. | Credit the member who revised these sections. |

## 5. [Module interfaces](../../analysis-and-design/modules.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Documented optional project-row locking for test chat, batch version-number lookup, knowledge chunks for exported packages, and nullable prompt and completion token totals on agent answers.

## 6. [UI design guide](../../analysis-and-design/ui-design/README.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Updated the implementation status of Delivery, TestChat and PublicChat. Added the R11 layout decisions for usage cards, incident messaging, deployment settings, share-key rotation and conversation transcripts.

## 7. [Development setup](../../analysis-and-design/dev-setup.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Added instructions for trying the seeded hosted agent and its widget locally, including the development demo URL and how the page loads the widget.

## 8. [Team onboarding index](../../onboarding/README.md)
> Performed by: M5 - Bế Trọng Cường | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M5 - Bế Trọng Cường

Added the planned PA4 dates and links to the common Sprint 4 instructions and the five member guides.
