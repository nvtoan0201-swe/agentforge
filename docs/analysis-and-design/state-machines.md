# AgentForge State Machines

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- Each stateful object has one owner module. Only that module changes the status column, and
     only through the transitions listed here. Any other transition returns the module's
     *_INVALID_STATE (or listed) error code. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 02/11/2026 | Dương Văn Phước | docs: define project version tracking for feature 005 |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.3 | 06/11/2026 | Nguyễn Văn Toàn | refactor: apply review findings and fix the login sequence diagram |
| 1.4 | 24/12/2026 | Nguyễn Văn Toàn | docs: add the planned auto-approval and agent update transitions (AF-120) |

## 1. Overview
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Object | Owner module | Statuses |
|---|---|---|
| User account | `accounts` | `ACTIVE`, `BLOCKED` |
| Builder profile | `accounts` | `PENDING`, `APPROVED`, `REJECTED` |
| Request | `requests` | `DRAFT`, `PUBLISHED`, `ASSIGNED`, `CANCELLED` |
| Proposal | `proposals` | `SUBMITTED`, `ACCEPTED`, `REJECTED`, `WITHDRAWN` |
| Project | `proposals` | `IN_PROGRESS`, `SUBMITTED`, `REVISION_REQUESTED`, `APPROVED`, `CANCELLED`, `DISPUTED` |
| Agent version | `agents` | `SUBMITTED`, `CHANGES_REQUESTED`, `APPROVED` |
| Document | `agents` | `PROCESSING`, `READY`, `FAILED` |
| Chat session | `testchat` | `OPEN`, `CLOSED` |
| Escrow | `wallet` | `HELD`, `RELEASED`, `REFUNDED` |
| Violation report | `admin` | `OPEN`, `RESOLVED` |
| Deployment (hosted agent) | `delivery` | `ACTIVE`, `PAUSED` |

Each transition table lists the event, who may trigger it, the conditions that must hold, and the side effects that happen in the same database transaction.

## 2. Request
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
stateDiagram-v2
    [*] --> DRAFT: client describes need
    DRAFT --> DRAFT: answer questions / edit brief
    DRAFT --> PUBLISHED: client publishes
    DRAFT --> CANCELLED: client cancels
    PUBLISHED --> ASSIGNED: client selects a builder
    PUBLISHED --> CANCELLED: client cancels
    ASSIGNED --> [*]
    CANCELLED --> [*]
```

*Figure 2.1: Request lifecycle.*

| From | To | Event | Who | Conditions | Side effects |
|---|---|---|---|---|---|
| — | `DRAFT` | Create request | Client | Description is 20–5,000 characters | AI generates 2–3 follow-up questions |
| `DRAFT` | `DRAFT` | Answer questions | Client (owner) | All questions answered | AI generates the brief |
| `DRAFT` | `DRAFT` | Edit | Client (owner) | — | — |
| `DRAFT` | `PUBLISHED` | Publish | Client (owner) | Title, brief, budget and a future deadline are set (`REQUEST_INCOMPLETE`) | `published_at` is set |
| `DRAFT`, `PUBLISHED` | `CANCELLED` | Cancel | Client (owner) | — | `RequestCancelled` published; `proposals` marks open proposals `REJECTED` |
| `PUBLISHED` | `ASSIGNED` | Select builder | Client (owner), through `proposals` | Proposal is `SUBMITTED` | See Section 4 |

A published request cannot be edited, because builders may already have priced it. To change it, the client cancels it and creates a new one.

## 3. Proposal
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
stateDiagram-v2
    [*] --> SUBMITTED: approved builder sends proposal
    SUBMITTED --> ACCEPTED: client selects it
    SUBMITTED --> REJECTED: another proposal accepted / request cancelled
    SUBMITTED --> WITHDRAWN: builder withdraws
    ACCEPTED --> [*]
    REJECTED --> [*]
    WITHDRAWN --> [*]
```

*Figure 3.1: Proposal lifecycle.*

| From | To | Event | Who | Conditions | Side effects |
|---|---|---|---|---|---|
| — | `SUBMITTED` | Submit | Approved builder | Request is `PUBLISHED`; no other proposal from this builder (`PROPOSAL_ALREADY_SUBMITTED`) | — |
| `SUBMITTED` | `WITHDRAWN` | Withdraw | Builder (owner) | — | — |
| `SUBMITTED` | `ACCEPTED` | Select | Client (request owner) | Request is `PUBLISHED`; client has enough balance | Project created, escrow held, request `ASSIGNED` |
| `SUBMITTED` | `REJECTED` | Other proposal accepted, or request cancelled | System | — | — |

## 4. Project
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M2 - Dương Văn Phước

```mermaid
stateDiagram-v2
    [*] --> IN_PROGRESS: client selects builder (escrow held)
    IN_PROGRESS --> SUBMITTED: builder submits version
    IN_PROGRESS --> CANCELLED: client cancels before first submission (refund)
    SUBMITTED --> REVISION_REQUESTED: client requests changes (max 2)
    REVISION_REQUESTED --> SUBMITTED: builder submits new version
    SUBMITTED --> APPROVED: client approves (release 90/10)
    IN_PROGRESS --> DISPUTED: violation reported
    SUBMITTED --> DISPUTED: violation reported
    REVISION_REQUESTED --> DISPUTED: violation reported
    DISPUTED --> APPROVED: admin releases
    DISPUTED --> CANCELLED: admin refunds
    DISPUTED --> IN_PROGRESS: admin dismisses (previous status restored)
    APPROVED --> [*]
    CANCELLED --> [*]
```

*Figure 4.1: Project lifecycle. On dismissal, the project returns to the status it had before the dispute (`IN_PROGRESS`, `SUBMITTED` or `REVISION_REQUESTED`); only one arrow is drawn.*

| From | To | Event | Who | Conditions | Side effects |
|---|---|---|---|---|---|
| — | `IN_PROGRESS` | Select builder | Client | Section 3 | `EscrowService.hold`. The `agents` module creates the project's agent row with an empty draft the first time the agent is opened, because `proposals` may not call `agents` |
| `IN_PROGRESS`, `REVISION_REQUESTED` | `SUBMITTED` | Submit version | Builder (member) | Draft is valid; all referenced documents are `READY` | `ProjectService.mark_submitted` increments `projects.latest_version_no`; the agents module inserts the matching `agent_versions` row in the same transaction; older `OPEN` chat sessions are `CLOSED` |
| `SUBMITTED` | `REVISION_REQUESTED` | Request changes | Client (member) | `revision_count < 2` (`REVISION_LIMIT_REACHED`); feedback is 1–2,000 characters | `revision_count + 1`; `ProjectChangesRequested` published and the latest version becomes `CHANGES_REQUESTED`; feedback saved as a project note |
| `SUBMITTED` | `APPROVED` | Approve | Client (member) | — | `EscrowService.release`; `ProjectApproved` and `ProjectClosed` published; the latest version becomes `APPROVED`; `delivery` creates an `ACTIVE` deployment |
| `IN_PROGRESS` | `CANCELLED` | Cancel | Client (member) | `projects.latest_version_no = 0`; otherwise `PROJECT_ALREADY_SUBMITTED` | `EscrowService.refund`; `ProjectClosed` published |
| `IN_PROGRESS`, `SUBMITTED`, `REVISION_REQUESTED` | `DISPUTED` | Report violation | Client or builder (member) | No open report (`REPORT_ALREADY_OPEN`) | `status_before_dispute` saved |
| `DISPUTED` | `APPROVED` | Resolve: release | Admin | Report is `OPEN`; `status_before_dispute` is `SUBMITTED` or `REVISION_REQUESTED`, so a submitted version exists | `EscrowService.release`; events as for approval |
| `DISPUTED` | `CANCELLED` | Resolve: refund | Admin | Report is `OPEN` | `EscrowService.refund`; `ProjectClosed` published |
| `DISPUTED` | previous status | Resolve: dismiss | Admin | Report is `OPEN` | `status_before_dispute` cleared |

After two revision requests, the client can only approve the latest version or report a violation.

## 5. Agent Version and Document
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
stateDiagram-v2
    state "Agent version" as AV {
        [*] --> SUBMITTED
        SUBMITTED --> CHANGES_REQUESTED: client requests changes
        SUBMITTED --> APPROVED: project approved
        CHANGES_REQUESTED --> APPROVED: admin resolves a dispute with RELEASE
    }
    state "Document" as DOC {
        [*] --> PROCESSING: uploaded
        PROCESSING --> READY: text extracted and embedded
        PROCESSING --> FAILED: unreadable file
    }
```

*Figure 5.1: Agent version and document lifecycles.*

- An agent version's `config` never changes. Only its `status` changes, and only as a side effect of the project transitions above.
- `CHANGES_REQUESTED` may become `APPROVED` only when an administrator resolves a disputed `REVISION_REQUESTED` project with `RELEASE`. A disputed `IN_PROGRESS` project has no version and can only be refunded or dismissed.
- Document processing (text extraction, chunking, embedding) runs as a FastAPI background task right after the upload. The frontend polls `GET /projects/{id}/documents` until the status is `READY` or `FAILED`. A `FAILED` document can only be deleted and uploaded again.
- Background tasks do not survive a restart, so after start-up the backend processes, in the background, every document still `PROCESSING`. A document is locked while it is processed, so it is never processed twice at the same time.
- Members can upload and delete project documents until the project is `APPROVED` or `CANCELLED`; after that both return `PROJECT_INVALID_STATE`.

## 6. Escrow
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
stateDiagram-v2
    [*] --> HELD: hold (client wallet debited)
    HELD --> RELEASED: release (90% builder, 10% platform)
    HELD --> REFUNDED: refund (100% client)
    RELEASED --> [*]
    REFUNDED --> [*]
```

*Figure 6.1: Escrow lifecycle.*

Escrow transitions are called only by `ProjectService` (see [modules.md](modules.md), Section 7). Calling `release` or `refund` on an escrow that is not `HELD` raises `ESCROW_NOT_HELD`, which makes a duplicated request harmless.

## 7. Deployment
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: project approved
    ACTIVE --> PAUSED: client pauses
    PAUSED --> ACTIVE: client resumes
```

*Figure 7.1: Deployment lifecycle. Running out of credit or reaching a daily limit does not change the status; it makes the agent temporarily unavailable until the client tops up or the next day starts.*

| From | To | Event | Who | Conditions | Side effects |
|---|---|---|---|---|---|
| — | `ACTIVE` | Project approved | System (`ProjectApproved` handler) | Project `APPROVED` | New `public_key` |
| `ACTIVE` | `PAUSED` | Pause | Client (member) | — | Open visitor conversations get `DEPLOYMENT_UNAVAILABLE` |
| `PAUSED` | `ACTIVE` | Resume | Client (member) | — | — |
| any | same | Rotate key | Client (member) | — | New `public_key`; the old link and widget code stop working |

A hosted agent answers a visitor only when **all** of these hold, checked in this order: status is `ACTIVE`; the origin is allowed; the conversation has fewer than 50 visitor messages; `answers_today` is below the deployment's daily limit; the platform's global daily limit is not reached; the client's wallet balance covers one answer. A failed check sets `last_issue` (except for the first three) and returns `DEPLOYMENT_UNAVAILABLE` or `CONVERSATION_MESSAGE_LIMIT`.

## 8. Accounts, Chat Sessions and Reports
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Object | From | To | Event | Who | Side effects |
|---|---|---|---|---|---|
| User | `ACTIVE` | `BLOCKED` | Block | Admin | All refresh tokens revoked. Projects in progress are not changed; the admin handles them through reports. |
| User | `BLOCKED` | `ACTIVE` | Unblock | Admin | — |
| Builder profile | — | `PENDING` | Create profile | Builder | — |
| Builder profile | `PENDING`, `REJECTED` | `APPROVED` | Approve | Admin | — |
| Builder profile | `PENDING` | `REJECTED` | Reject | Admin | The builder can edit the profile, which sets it back to `PENDING`. |
| Builder profile | `APPROVED` | `PENDING` | — | — | Not allowed. Editing an approved profile keeps it `APPROVED`. |
| Chat session | `OPEN` | `CLOSED` | A newer version is submitted, or the project is approved or cancelled | System | — |
| Violation report | `OPEN` | `RESOLVED` | Resolve with `RELEASE`, `REFUND` or `DISMISS` | Admin | Project transition from Section 4 |

A chat session also stops accepting messages after 50 client messages (`CHAT_MESSAGE_LIMIT`), but it stays `OPEN` so that its history can still be read. The client can open a new session for the same version.

## 9. Planned Transitions (Not Implemented)
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

The two use cases added in PA5, [UC-008-05 Auto-approve after review period](../requirements/use-cases/008-testchat.md#uc-008-05-auto-approve-after-review-period) and [UC-009-10 Update approved agent](../requirements/use-cases/009-delivery.md#uc-009-10-update-approved-agent), are planned only. The PA5 code has none of the transitions below, so Sections 1 to 8 still describe the application exactly.

```mermaid
stateDiagram-v2
    state "Project" as P {
        state "SUBMITTED" as P_SUB
        state "APPROVED" as P_APP
        [*] --> P_SUB
        P_SUB --> P_APP: review deadline passed (System, planned)
    }
    state "Agent update (planned)" as U {
        state "REQUESTED" as U_REQ
        state "SUBMITTED" as U_SUB
        state "APPROVED" as U_APP
        state "CANCELLED" as U_CAN
        [*] --> U_REQ: client requests an update
        U_REQ --> U_SUB: builder submits a new version
        U_SUB --> U_REQ: client sends feedback
        U_SUB --> U_APP: client approves update
        U_REQ --> U_CAN: client cancels
        U_SUB --> U_CAN: client keeps current version
        U_APP --> [*]
        U_CAN --> [*]
    }
```

*Figure 9.1: Planned transitions. The project transition reuses the existing `SUBMITTED` → `APPROVED` side effects; the agent update would be a new object owned by the `delivery` module.*

| Object | From | To | Event | Who | Conditions | Side effects |
|---|---|---|---|---|---|---|
| Project | `SUBMITTED` | `APPROVED` | Review deadline passed | System (scheduled job) | 7 days after the latest submission, or after a dismissed dispute; project and escrow rows locked and re-checked | As for Approve in Section 4: `EscrowService.release`, `ProjectApproved` and `ProjectClosed`, version `APPROVED`, `ACTIVE` deployment; the approval is marked as automatic |
| Agent update | — | `REQUESTED` | Request update | Client (member) | Project `APPROVED`; no update open | Request saved as a project note; the draft starts from the approved version |
| Agent update | `REQUESTED` | `SUBMITTED` | Submit version | Builder (member) | As for Submit version in Section 4 | New agent version `SUBMITTED`; test chat opens for it; project stays `APPROVED` |
| Agent update | `SUBMITTED` | `REQUESTED` | Send feedback | Client (member) | Feedback is 1–2,000 characters | Version `CHANGES_REQUESTED`; feedback saved as a project note |
| Agent update | `SUBMITTED` | `APPROVED` | Approve update | Client (member) | — | Version `APPROVED`; the deployment serves it; public key and counters unchanged; no money moves |
| Agent update | `REQUESTED`, `SUBMITTED` | `CANCELLED` | Cancel, or keep current version | Client (member) | — | Deployment unchanged |

With these transitions an `APPROVED` project could have more than one `APPROVED` version. The deployment would then serve the newest approved version, and Section 5's rule that a version becomes `APPROVED` only through a project transition would gain the update approval as a second path.
