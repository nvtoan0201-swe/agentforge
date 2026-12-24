# AgentForge Use-Case Model

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA3-2026

<!-- AF-62. IDs, names and actor roles follow the fixed PA3 catalog. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 11/11/2026 | Dương Văn Phước | docs: model all PA3 use cases and requirement coverage (AF-62) |
| 1.1 | 24/12/2026 | Nguyễn Văn Toàn | docs: add the planned use cases UC-008-05 and UC-009-10 (AF-120) |

## 1. Scope and Notation
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

This model covers the eight functional groups and both AI features in the [PA3 Vision Document](../pa3/vision-document.md), especially its Section 5.11 requirement register. Its 74 use-case IDs and names follow the fixed catalog in the [shared PA3 guide](../../onboarding/pa3-common.md#3-danh-sách-use-case-cố-định). Detailed flows and alternative paths remain in the linked group specifications. PA5 adds two planned use cases outside that catalog, UC-008-05 Auto-approve after review period and UC-009-10 Update approved agent. They are drawn with dashed borders and are not implemented in the PA5 application.

The use-case views use Mermaid `flowchart LR`: circles represent actors, stadium nodes represent use cases, and a named subgraph marks the AgentForge boundary for that view. A plain line is an actor association, not a time sequence. A dotted arrow labelled «include» points from the including case to its required behavior; «extend» points from conditional recovery to the case it extends. The actor hierarchy uses Mermaid `classDiagram` and hollow-triangle generalization arrows. These are use-case views, not the sequential workflow diagrams in Vision Section 5.8.

A cross-group node keeps its original ID and ownership. **System** denotes internal behavior, not an external actor, so it has no actor circle. Sign-in, approval status, ownership, schema validation, limits and allowed project states are preconditions or constraints, not new use-case IDs. The diagrams do not grant any additional access beyond the [permission matrix](../../analysis-and-design/auth-and-permissions.md) and [state machines](../../analysis-and-design/state-machines.md).

## 2. Actors
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

**Guest** is a person who is not signed in and can register, sign in or recover access to an account. Guest is distinct from Customer; the old Accounts specification's word Visitor refers to this Guest role.

**User** is the general actor for an authenticated marketplace account. Client, Builder and Administrator specialize User and inherit only User's associations. An account has one role; generalization does not let a Client act as an Administrator or Builder.

**Client** owns requests and commissioned projects, chooses a builder, tests and approves the submitted agent, manages hosted delivery and pays using simulated credit. Private project access is limited to the client's own projects.

**Builder** maintains a profile, finds work and configures agents through forms. Approval is required to participate in the request marketplace; agent changes require assignment to the project and an editable state.

**Administrator** manages builder approval, account status, templates, reports and transaction oversight. It does not inherit ownership of private customer conversations.

**Customer** is the client's customer who uses a hosted agent through its public link or widget without an AgentForge account. The design documents also call this role Visitor; Customer is the fixed actor name used throughout this model.

**AI Provider** is the external supporting service for brief generation, knowledge-grounded test chat and hosted answers. Configured business API calls are described inside those chat flows; the fixed PA3 catalog does not introduce a separate Business API actor.

```mermaid
classDiagram
    direction LR
    class User {
        <<actor>>
    }
    class Client {
        <<actor>>
    }
    class Builder {
        <<actor>>
    }
    class Administrator {
        <<actor>>
    }
    User <|-- Client
    User <|-- Builder
    User <|-- Administrator
```

*Figure 1: Client, Builder and Administrator specialize the general User actor.*

The generalization arrow points toward User. Guest, Customer and AI Provider are independent roles and inherit none of User's authenticated operations.

## 3. System Overview
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Guest(("Guest"))
    User(("User"))
    Client(("Client"))
    Builder(("Builder"))
    Administrator(("Administrator"))
    Customer(("Customer"))
    AIProvider(("AI Provider"))
    subgraph AgentForge["AgentForge - functional groups"]
        G002["002 Accounts and Profiles"]
        G003["003 AI-assisted Request Posting"]
        G004["004 Wallet and Escrow"]
        G005["005 Proposals and Builder Selection"]
        G006["006 Agent Configuration"]
        G007["007 Administration"]
        G008["008 Test Chat and Approval"]
        G009["009 Delivery and Reviews"]
    end
    Guest --- G002
    User --- G002
    User --- G004
    User --- G005
    User --- G009
    Client --- G003
    Client --- G005
    Client --- G007
    Client --- G008
    Client --- G009
    Builder --- G003
    Builder --- G005
    Builder --- G006
    Builder --- G007
    Builder --- G008
    Builder --- G009
    Administrator --- G003
    Administrator --- G005
    Administrator --- G006
    Administrator --- G007
    Customer --- G009
    AIProvider --- G003
    AIProvider --- G008
    AIProvider --- G009
```

*Figure 2: Actors and the eight functional groups inside AgentForge.*

The rectangular group nodes are packages, not additional use cases. The following diagrams expand them into the fixed use cases; associations to a package do not authorize every operation in that package.

## 4. 002 Accounts and Profiles
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Guest(("Guest"))
    User(("User"))
    Builder(("Builder"))
    subgraph AgentForge["AgentForge - 002 Accounts and Profiles"]
        UC00201(["UC-002-01 Register"])
        UC00202(["UC-002-02 Sign in"])
        UC00203(["UC-002-03 Reload session"])
        UC00204(["UC-002-04 Rotate session"])
        UC00205(["UC-002-05 Sign out"])
        UC00206(["UC-002-06 Request password reset"])
        UC00207(["UC-002-07 Reset password"])
        UC00208(["UC-002-08 Maintain account"])
        UC00209(["UC-002-09 Create or edit builder profile"])
        UC00210(["UC-002-10 View builder profile"])
        UC00211(["UC-002-11 Change account status"])
        UC00212(["UC-002-12 Change builder approval"])
        subgraph Related["Related groups"]
            UC00401(["UC-004-01 Create user wallet"])
        end
    end
    Guest --- UC00201
    Guest --- UC00202
    Guest --- UC00206
    Guest --- UC00207
    User --- UC00203
    User --- UC00204
    User --- UC00205
    User --- UC00208
    User --- UC00210
    Builder --- UC00209
    UC00203 -.->|"«include»"| UC00204
    UC00201 -.->|"«include»"| UC00401
```

*Figure 3: Accounts and Profiles use cases and their cross-group dependencies.*

Guest interacts with registration, sign-in and password recovery. User interacts with session and account/profile views; internal account-status and approval changes are invoked from group 007, and registration includes wallet creation. See [002-accounts.md](002-accounts.md) for the detailed flows.

## 5. 003 AI-assisted Request Posting
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Client(("Client"))
    Builder(("Builder"))
    Administrator(("Administrator"))
    AIProvider(("AI Provider"))
    subgraph AgentForge["AgentForge - 003 AI-assisted Request Posting"]
        UC00301(["UC-003-01 Create request"])
        UC00302(["UC-003-02 Answer AI questions"])
        UC00303(["UC-003-03 Edit draft"])
        UC00304(["UC-003-04 Publish request"])
        UC00305(["UC-003-05 Browse requests"])
        UC00306(["UC-003-06 View own requests"])
        UC00307(["UC-003-07 Open request detail"])
        UC00308(["UC-003-08 Cancel request"])
        UC00309(["UC-003-09 Assign request"])
        UC00310(["UC-003-10 Recover from AI failure"])
        subgraph Related["Related groups"]
            UC00514(["UC-005-14 Handle request cancellation"])
        end
    end
    Client --- UC00301
    Client --- UC00302
    Client --- UC00303
    Client --- UC00304
    Client --- UC00306
    Client --- UC00307
    Client --- UC00308
    Client --- UC00310
    Builder --- UC00305
    Builder --- UC00307
    Administrator --- UC00305
    Administrator --- UC00307
    AIProvider --- UC00301
    AIProvider --- UC00302
    AIProvider --- UC00310
    UC00301 -.->|"«include»"| UC00302
    UC00308 -.->|"«include»"| UC00514
    UC00310 -.->|"«extend» [AI failure]"| UC00301
    UC00310 -.->|"«extend» [AI failure]"| UC00302
```

*Figure 4: AI-assisted Request Posting use cases and their cross-group dependencies.*

Create request includes answering the AI questions in the complete request-posting scenario; the API first creates a draft and the Client may leave it unfinished. Recovery extends creation or answering only on provider failure, and cancelling a request includes handling its open proposals. See [003-requests.md](003-requests.md) for the detailed flows.

## 6. 004 Wallet and Escrow
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Client(("Client"))
    User(("User"))
    subgraph AgentForge["AgentForge - 004 Wallet and Escrow"]
        UC00401(["UC-004-01 Create user wallet"])
        UC00402(["UC-004-02 Top up"])
        UC00403(["UC-004-03 View wallet"])
        UC00404(["UC-004-04 View transactions"])
        UC00405(["UC-004-05 Hold escrow"])
        UC00406(["UC-004-06 Release escrow"])
        UC00407(["UC-004-07 Refund escrow"])
        UC00408(["UC-004-08 Check hosted-answer payment"])
        UC00409(["UC-004-09 Charge hosted answer"])
        UC00410(["UC-004-10 List all transactions"])
        subgraph Related["Related groups"]
            UC00201(["UC-002-01 Register"])
            UC00505(["UC-005-05 Select builder"])
            UC00508(["UC-005-08 Cancel project"])
            UC00704(["UC-007-04 Resolve report"])
            UC00705(["UC-007-05 View all transactions"])
            UC00802(["UC-008-02 Approve agent"])
            UC00906(["UC-009-06 Chat with hosted agent"])
        end
    end
    Client --- UC00402
    User ---|"[Client or Builder]"| UC00403
    User ---|"[Client or Builder]"| UC00404
    UC00201 -.->|"«include»"| UC00401
    UC00505 -.->|"«include»"| UC00405
    UC00802 -.->|"«include»"| UC00406
    UC00508 -.->|"«include»"| UC00407
    UC00704 -.->|"«include» [RELEASE]"| UC00406
    UC00704 -.->|"«include» [REFUND]"| UC00407
    UC00906 -.->|"«include»"| UC00408
    UC00906 -.->|"«include»"| UC00409
    UC00705 -.->|"«include»"| UC00410
```

*Figure 5: Wallet and Escrow use cases and their cross-group dependencies.*

Client can add demo credit, and User can view the permitted wallet and transaction history (the role guard limits these views to Client or Builder); no real payment gateway is involved. The settlement includes on Resolve report apply only to the selected RELEASE or REFUND outcome; they are mutually exclusive, and DISMISS moves no funds. Hosted payment checks precede generation and the final locked charge occurs only for a successful answer; failure does not charge. See [004-wallet.md](004-wallet.md) for the detailed flows.

## 7. 005 Proposals and Builder Selection
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Builder(("Builder"))
    Client(("Client"))
    Administrator(("Administrator"))
    User(("User"))
    subgraph AgentForge["AgentForge - 005 Proposals and Builder Selection"]
        UC00501(["UC-005-01 Submit proposal"])
        UC00502(["UC-005-02 View own proposals"])
        UC00503(["UC-005-03 Compare proposals"])
        UC00504(["UC-005-04 Withdraw proposal"])
        UC00505(["UC-005-05 Select builder"])
        UC00506(["UC-005-06 List projects"])
        UC00507(["UC-005-07 View project"])
        UC00508(["UC-005-08 Cancel project"])
        UC00509(["UC-005-09 Submit version"])
        UC00510(["UC-005-10 Request changes"])
        UC00511(["UC-005-11 Approve project"])
        UC00512(["UC-005-12 Open dispute"])
        UC00513(["UC-005-13 Resolve dispute"])
        UC00514(["UC-005-14 Handle request cancellation"])
        subgraph Related["Related groups"]
            UC00309(["UC-003-09 Assign request"])
            UC00405(["UC-004-05 Hold escrow"])
            UC00406(["UC-004-06 Release escrow"])
            UC00407(["UC-004-07 Refund escrow"])
        end
    end
    Builder --- UC00501
    Builder --- UC00502
    Builder --- UC00504
    Builder --- UC00507
    Client --- UC00503
    Client --- UC00505
    Client --- UC00507
    Client --- UC00508
    Administrator --- UC00503
    Administrator --- UC00507
    User --- UC00506
    UC00505 -.->|"«include»"| UC00405
    UC00505 -.->|"«include»"| UC00309
    UC00508 -.->|"«include»"| UC00407
    UC00511 -.->|"«include»"| UC00406
```

*Figure 6: Proposals and Builder Selection use cases and their cross-group dependencies.*

Approved builders submit and manage proposals; the Client compares them and selects one while the Administrator can inspect them. Selection includes holding escrow and assigning the request atomically; cancelling a project includes refunding escrow only before any submission. System lifecycle cases are invoked by groups 006, 007 and 008 and have no independent human initiator. See [005-proposals.md](005-proposals.md) for the detailed flows.

## 8. 006 Agent Configuration
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Builder(("Builder"))
    Administrator(("Administrator"))
    subgraph AgentForge["AgentForge - 006 Agent Configuration"]
        UC00601(["UC-006-01 Start agent from template"])
        UC00602(["UC-006-02 Configure instructions and sample answers"])
        UC00603(["UC-006-03 Upload documents"])
        UC00604(["UC-006-04 Configure handoff rules"])
        UC00605(["UC-006-05 Configure API actions with mock responses"])
        UC00606(["UC-006-06 Manage skills"])
        UC00607(["UC-006-07 Save skill to library"])
        UC00608(["UC-006-08 Import skill from library"])
        UC00609(["UC-006-09 Submit agent version"])
        UC00610(["UC-006-10 Manage templates"])
        subgraph Related["Related groups"]
            UC00509(["UC-005-09 Submit version"])
        end
    end
    Builder --- UC00601
    Builder --- UC00602
    Builder --- UC00603
    Builder --- UC00604
    Builder --- UC00605
    Builder --- UC00606
    Builder --- UC00607
    Builder --- UC00608
    Builder --- UC00609
    Administrator --- UC00610
    UC00609 -.->|"«include»"| UC00509
```

*Figure 7: Agent Configuration use cases and their cross-group dependencies.*

The Builder configures instructions, documents, actions and reusable skills, then submits a version; submission includes the project lifecycle transition in UC-005-09. The Administrator manages templates, while the document permissions also let the project Client upload documents as specified in UC-006-03. The primary Builder association follows the fixed catalog; this view does not remove the Client permission or add another use-case ID. See [006-agents.md](006-agents.md) for the detailed flows.

## 9. 007 Administration
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

```mermaid
flowchart LR
    Administrator(("Administrator"))
    Client(("Client"))
    Builder(("Builder"))
    subgraph AgentForge["AgentForge - 007 Administration"]
        UC00701(["UC-007-01 Approve or reject builder"])
        UC00702(["UC-007-02 Block or unblock user"])
        UC00703(["UC-007-03 Report violation"])
        UC00704(["UC-007-04 Resolve report"])
        UC00705(["UC-007-05 View all transactions"])
        subgraph Related["Related groups"]
            UC00211(["UC-002-11 Change account status"])
            UC00212(["UC-002-12 Change builder approval"])
            UC00410(["UC-004-10 List all transactions"])
            UC00512(["UC-005-12 Open dispute"])
            UC00513(["UC-005-13 Resolve dispute"])
        end
    end
    Administrator --- UC00701
    Administrator --- UC00702
    Administrator --- UC00704
    Administrator --- UC00705
    Client --- UC00703
    Builder --- UC00703
    UC00701 -.->|"«include»"| UC00212
    UC00702 -.->|"«include»"| UC00211
    UC00703 -.->|"«include»"| UC00512
    UC00704 -.->|"«include»"| UC00513
    UC00705 -.->|"«include»"| UC00410
```

*Figure 8: Administration use cases and their cross-group dependencies.*

Administrator decisions include the internal account, approval, dispute and transaction behaviors owned by other groups. Client and Builder can report a violation, which includes opening a dispute; release, refund and dismissal remain guarded resolution outcomes, with the corresponding settlement dependencies shown in group 004. See [007-administration.md](007-administration.md) for the detailed flows.

## 10. 008 Test Chat and Approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

```mermaid
flowchart LR
    Client(("Client"))
    Builder(("Builder"))
    AIProvider(("AI Provider"))
    subgraph AgentForge["AgentForge - 008 Test Chat and Approval"]
        UC00801(["UC-008-01 Test agent in chat"])
        UC00802(["UC-008-02 Approve agent"])
        UC00803(["UC-008-03 Request changes"])
        UC00804(["UC-008-04 Write project note"])
        UC00805(["UC-008-05 Auto-approve after review period (planned)"])
        subgraph Related["Related groups"]
            UC00406(["UC-004-06 Release escrow"])
            UC00510(["UC-005-10 Request changes"])
            UC00511(["UC-005-11 Approve project"])
        end
    end
    Client --- UC00801
    Client --- UC00802
    Client --- UC00803
    Client --- UC00804
    Builder --- UC00804
    AIProvider --- UC00801
    UC00802 -.->|"«include»"| UC00511
    UC00511 -.->|"«include»"| UC00406
    UC00803 -.->|"«include»"| UC00510
    UC00805 -.->|"«include»"| UC00511
    classDef planned stroke-dasharray: 5 5
    class UC00805 planned
```

*Figure 9: Test Chat and Approval use cases and their cross-group dependencies.*

The Client tests the latest submitted version, approves it or requests changes; Client and Builder coordinate through persistent project notes. Test chat uses the AI Provider for skill selection and grounded answers, applies handoff rules and returns mock action responses. Approval includes the project transition and escrow release, while a revision includes the project change-request transition; neither decision requires a new AI call. The planned UC-008-05 is run by the System, so it has no actor line: when the client does not decide within 7 days of a submission, it approves the version through the same Approve project behavior. See [008-testchat.md](008-testchat.md) for the detailed flows.

## 11. 009 Delivery and Reviews
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

```mermaid
flowchart LR
    Client(("Client"))
    Customer(("Customer"))
    Builder(("Builder"))
    User(("User"))
    AIProvider(("AI Provider"))
    subgraph AgentForge["AgentForge - 009 Delivery and Reviews"]
        UC00901(["UC-009-01 View hosted agent"])
        UC00902(["UC-009-02 Pause or resume hosted agent"])
        UC00903(["UC-009-03 Change hosted agent settings"])
        UC00904(["UC-009-04 Rotate public key"])
        UC00905(["UC-009-05 View visitor conversations and usage"])
        UC00906(["UC-009-06 Chat with hosted agent"])
        UC00907(["UC-009-07 Download agent package"])
        UC00908(["UC-009-08 Write review"])
        UC00909(["UC-009-09 View reviews"])
        UC00910(["UC-009-10 Update approved agent (planned)"])
        subgraph Related["Related groups"]
            UC00408(["UC-004-08 Check hosted-answer payment"])
            UC00409(["UC-004-09 Charge hosted answer"])
            UC00609(["UC-006-09 Submit agent version"])
            UC00801(["UC-008-01 Test agent in chat"])
        end
    end
    Client --- UC00901
    Client --- UC00902
    Client --- UC00903
    Client --- UC00904
    Client --- UC00905
    Client --- UC00907
    Client --- UC00908
    Customer --- UC00906
    Builder --- UC00908
    User --- UC00909
    AIProvider --- UC00906
    UC00906 -.->|"«include»"| UC00408
    UC00906 -.->|"«include»"| UC00409
    Client --- UC00910
    Builder --- UC00910
    UC00910 -.->|"«include»"| UC00609
    UC00910 -.->|"«include»"| UC00801
    classDef planned stroke-dasharray: 5 5
    class UC00910 planned
```

*Figure 10: Delivery and Reviews use cases and their cross-group dependencies.*

Client controls the approved hosted agent, shares its link/widget, inspects usage and visitor conversations, or downloads the approved package. Customer chat uses the AI Provider and includes payment checking and charging for a successful answer, while both collaborators can write reviews and User can view them. The downloaded package runs outside the AgentForge boundary with the client's key; executing that package is not a new marketplace use case. In the planned UC-009-10 the Client asks for a free update, the Builder submits a new version and the Client tests and approves it, while the hosted agent keeps the previous approved version. See [009-delivery.md](009-delivery.md) for the detailed flows.

## 12. Requirements Coverage
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M1 - Nguyễn Văn Toàn

The table maps every FR in [Vision Section 5.11](../pa3/vision-document.md#511-functional-requirements) to existing use cases. FR-03 is a cross-cutting role/ownership constraint on protected operations; its listed cases are representative access points, not an exhaustive permission list. Conditions such as transaction atomicity, the revision cap, immutable version content and mock isolation remain acceptance conditions on the mapped cases.

| Requirement | Vision feature | Use cases |
|---|---|---|
| FR-01 — Account access | 5.1 | UC-002-01, UC-002-02, UC-002-03, UC-002-04, UC-002-05, UC-002-06, UC-002-07 |
| FR-02 — Builder eligibility | 5.1 | UC-002-09, UC-002-10, UC-007-01, UC-002-12 |
| FR-03 — Resource access | 5.1 | UC-002-08, UC-003-06, UC-003-07, UC-005-06, UC-005-07, UC-009-05 |
| FR-04 — Publish request | 5.2 | UC-003-03, UC-003-04 |
| FR-05 — Find and propose | 5.2 | UC-003-05, UC-005-01, UC-005-02, UC-005-04 |
| FR-06 — Select builder | 5.2 | UC-005-03, UC-005-05, UC-003-09, UC-004-05 |
| FR-07 — Protect quoted scope | 5.2 | UC-003-08, UC-005-14 |
| FR-08 — Configure draft | 5.3 | UC-006-01, UC-006-02, UC-006-03, UC-006-04, UC-006-05 |
| FR-09 — Reuse skills | 5.3 | UC-006-06, UC-006-07, UC-006-08 |
| FR-10 — Submit version | 5.3 | UC-006-09, UC-005-09 |
| FR-11 — Test submitted version | 5.4 | UC-008-01 |
| FR-12 — Request revision | 5.4 | UC-008-03, UC-005-10, UC-008-04 |
| FR-13 — Approve delivery | 5.4 | UC-008-02, UC-005-11, UC-004-06, UC-009-01, UC-008-05 (planned) |
| FR-14 — Coordinate asynchronously | 5.4 | UC-008-04 |
| FR-15 — Wallet visibility | 5.5 | UC-004-01, UC-004-02, UC-004-03, UC-004-04 |
| FR-16 — Hold and release | 5.5 | UC-005-05, UC-004-05, UC-008-02, UC-004-06 |
| FR-17 — Cancel before submission | 5.5 | UC-005-08, UC-004-07 |
| FR-18 — Charge hosted answers | 5.5 | UC-009-06, UC-004-08, UC-004-09 |
| FR-19 — Host approved version | 5.6 | UC-009-01, UC-009-06, UC-009-10 (planned) |
| FR-20 — Control hosted usage | 5.6 | UC-009-02, UC-009-03, UC-009-04, UC-009-05 |
| FR-21 — Enforce availability | 5.6 | UC-009-06, UC-004-08, UC-004-09 |
| FR-22 — Optional package | 5.6 | UC-009-07 |
| FR-23 — Review collaboration | 5.6 | UC-009-08, UC-009-09 |
| FR-24 — Manage access and templates | 5.7 | UC-007-01, UC-002-12, UC-007-02, UC-002-11, UC-006-10 |
| FR-25 — Report violation | 5.7 | UC-007-03, UC-005-12 |
| FR-26 — Resolve dispute | 5.7 | UC-007-04, UC-005-13, UC-004-06, UC-004-07 |
| FR-27 — Inspect transactions | 5.7 | UC-007-05, UC-004-10 |
| FR-28 — Generate editable brief | 5.9 | UC-003-01, UC-003-02 |
| FR-29 — Handle generation failure | 5.9 | UC-003-10 |
| FR-30 — Ground and route answers | 5.10 | UC-008-01, UC-009-06 |
| FR-31 — Isolate action execution | 5.10 | UC-006-05, UC-008-01, UC-009-06 |
| FR-32 — Maintain account | 5.1 | UC-002-08 |
| FR-33 — Track requests | 5.2 | UC-003-06, UC-003-07 |
| FR-34 — Track projects | 5.2 | UC-005-06, UC-005-07 |

Every one of the 74 catalog cases is present in its group diagram and in the coverage table, including the System cases. The two planned cases are listed with their nearest requirement and marked as planned. The feature descriptions in Vision Sections 5.1–5.10 supply context; the table does not replace their requirements or the detailed alternative flows.

## 13. Model Boundaries and Verification
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The first AI feature is request questioning and brief generation (UC-003-01, UC-003-02, with failure recovery in UC-003-10). The second is knowledge-grounded test chat (UC-008-01); UC-009-06 reuses the same runtime for approved hosted agents rather than introducing a third AI feature. Skill selection, retrieval, handoff and action execution are steps within those fixed cases.

The conditional RELEASE/REFUND includes in group 004 follow the shared catalog and apply only in the matching report-resolution scenario. Repeated appearances of the same UC ID across diagrams represent one behavior, not repeated payment execution. Authentication, server validation and project membership are enforced on all applicable paths even where not drawn as individual nodes.

Sources of authority are the [PA3 fixed catalog](../../onboarding/pa3-common.md#3-danh-sách-use-case-cố-định), [permission matrix](../../analysis-and-design/auth-and-permissions.md), [state machines](../../analysis-and-design/state-machines.md), [API contract](../../analysis-and-design/api/openapi.yaml) and the eight linked specifications. Model syntax uses the official Mermaid [flowchart](https://mermaid.js.org/syntax/flowchart.html) and [class-diagram generalization](https://mermaid.js.org/syntax/classDiagram.html) notation. Rendering checks establish diagram syntax and layout; they do not establish application implementation or prototype completeness.
