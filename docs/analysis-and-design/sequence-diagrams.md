# AgentForge Sequence Diagrams

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- Only flows that cross module boundaries are drawn here, because these are where parallel
     work is most likely to drift. Participant names match the module names in modules.md, and
     calls between modules use the interface names from modules.md Section 5. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | refactor: apply review findings and fix the login sequence diagram |

## 1. Sign In, Refresh and Page Reload
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor U as User
    participant FE as Frontend (shared/api)
    participant ACC as accounts
    participant DB as Database

    U->>FE: Enter email and password
    FE->>ACC: POST /auth/login
    ACC->>DB: Load user by email
    alt account lock is active (any password)
        ACC-->>FE: 401 AUTH_INVALID_CREDENTIALS
    else unknown email or wrong password
        ACC->>DB: update failed-login window and count, lock after 5 in 15 minutes
        ACC-->>FE: 401 AUTH_INVALID_CREDENTIALS
    else password is valid
        alt blocked user
            ACC-->>FE: 403 USER_BLOCKED
        else active and unlocked
            ACC->>DB: Reset counter, insert refresh token hash
            ACC-->>FE: 200 {accessToken, user} + Set-Cookie af_refresh
            FE->>FE: Keep access token in memory
        end
    end

    Note over FE,ACC: 15 minutes later
    FE->>ACC: GET /users/me (expired token)
    ACC-->>FE: 401 TOKEN_EXPIRED
    FE->>ACC: POST /auth/refresh (cookie)
    ACC->>DB: Revoke old token, insert new token hash
    ACC-->>FE: 200 {accessToken} + new cookie
    FE->>ACC: Repeat GET /users/me
    ACC-->>FE: 200 {user}
```

*Figure 1.1: Sign-in and silent token refresh. On page reload the frontend calls `POST /auth/refresh` first, in the same way.*

## 2. AI Brief Generation
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor C as Client
    participant FE as Frontend
    participant REQ as requests
    participant AI as shared.ai.ChatModel
    participant LLM as OpenCode Go
    participant DB as Database

    C->>FE: Describe the need
    FE->>REQ: POST /requests {description}
    REQ->>AI: complete(question prompt, json)
    AI->>LLM: chat/completions
    LLM-->>AI: {"questions": [...]}
    AI-->>REQ: 2-3 questions
    REQ->>DB: Insert request DRAFT with follow_up
    REQ-->>FE: 201 {request with questions}
    C->>FE: Answer the questions
    FE->>REQ: POST /requests/{id}/answers {answers}
    REQ->>AI: complete(brief prompt, json)
    AI->>LLM: chat/completions
    LLM-->>AI: {"suggestedTitle": "...", "brief": {goal, requiredDocuments, sampleQuestions, scope, outOfScope}}
    AI-->>REQ: validated title suggestion and brief
    REQ->>DB: Save answers, brief and title when title is still empty
    REQ-->>FE: 200 {request with brief}
    C->>FE: Edit brief, set budget and deadline, publish
    FE->>REQ: PATCH /requests/{id}, then POST /requests/{id}/publish
    REQ-->>FE: 200 {request PUBLISHED}
    Note over AI,LLM: Timeout 30 s, one retry. Invalid JSON → AI_PROVIDER_ERROR, and the client can retry.
```

*Figure 2.1: Brief generation with follow-up questions.*

## 3. Select Builder and Hold Escrow
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor C as Client
    participant FE as Frontend
    participant PRO as proposals
    participant REQ as requests
    participant WAL as wallet
    participant DB as Database

    C->>FE: Click "Select builder"
    FE->>PRO: POST /proposals/{id}/select
    PRO->>DB: BEGIN
    PRO->>REQ: require_published(requestId) (row locked)
    PRO->>PRO: Check client owns the request, proposal is SUBMITTED
    PRO->>DB: Insert project IN_PROGRESS and flush
    alt project insert fails
        PRO->>DB: ROLLBACK
        PRO-->>FE: Return documented error
    else project created in transaction
        PRO->>WAL: EscrowService.hold(projectId, clientId, builderId, price)
        WAL->>DB: Lock client wallet, check balance
        alt balance too low
            WAL-->>PRO: WALLET_INSUFFICIENT_BALANCE
            PRO->>DB: ROLLBACK
            PRO-->>FE: 409 WALLET_INSUFFICIENT_BALANCE
            FE-->>C: Show message with a top-up link
        else enough balance
            WAL->>DB: Debit wallet, insert ESCROW_HOLD, insert escrow HELD
            WAL-->>PRO: escrowId
            PRO->>REQ: mark_assigned(requestId, builderId)
            PRO->>DB: proposal ACCEPTED, others REJECTED
            PRO->>DB: COMMIT
            PRO-->>FE: 200 {project}
        end
    end
```

*Figure 3.1: Selecting a builder holds the payment and creates the project in one transaction.*

## 4. Submit, Test, Approve and Download
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor B as Builder
    actor C as Client
    participant AGT as agents
    participant PRO as proposals
    participant TC as testchat
    participant WAL as wallet
    participant DEL as delivery

    B->>AGT: POST /projects/{id}/agent/submit
    AGT->>PRO: require_member, check status IN_PROGRESS or REVISION_REQUESTED
    AGT->>AGT: Validate draft, check documents READY
    AGT->>AGT: Insert agent_versions v(n+1)
    AGT->>PRO: mark_submitted(projectId)
    AGT-->>B: 201 {version}

    C->>TC: POST /projects/{id}/chat/sessions
    TC->>AGT: get_latest_version(projectId)
    TC-->>C: 201 {session}
    C->>TC: POST .../messages (see Section 5)
    TC-->>C: answer with citations

    alt client approves
        C->>TC: POST /projects/{id}/approve
        TC->>PRO: approve(projectId)
        PRO->>WAL: EscrowService.release(projectId)
        WAL->>WAL: Builder +90%, platform +10%, escrow RELEASED
        PRO->>PRO: Project APPROVED, publish ProjectApproved, ProjectClosed
        PRO->>AGT: ProjectApproved handler: mark latest version APPROVED
        PRO->>DEL: ProjectApproved handler: create ACTIVE deployment
        TC-->>C: 200 {project APPROVED}
        C->>DEL: GET /projects/{id}/deployment
        DEL-->>C: chatUrl and widgetSnippet to share
        Note over C,DEL: Optional: download the package to self-host
        C->>DEL: GET /projects/{id}/package
        DEL->>PRO: get_project (must be APPROVED)
        DEL->>AGT: get_latest_version, get_document_files
        DEL->>DEL: Build ZIP: agent.json, knowledge/ (files + index.json), run_agent.py, requirements.txt, .env.example, README.md
        DEL-->>C: 200 application/zip
    else client requests changes
        C->>TC: POST /projects/{id}/request-changes {feedback}
        TC->>PRO: request_changes(projectId)
        PRO-->>TC: REVISION_LIMIT_REACHED if 2 already used
        PRO->>PRO: Publish ProjectChangesRequested
        PRO->>AGT: Handler: mark latest version CHANGES_REQUESTED
        TC->>TC: Insert feedback as project note in the same transaction
        TC-->>C: 200 {project REVISION_REQUESTED}
    end
```

*Figure 4.1: From version submission to approval, payment release, the hosted agent and the optional package download.*

## 5. Knowledge-Grounded Test Chat
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor C as Client
    participant TC as testchat
    participant RT as agents.AgentRuntime
    participant KS as agents.KnowledgeService
    participant EMB as shared.ai.Embedder
    participant AI as shared.ai.ChatModel
    participant DB as Database

    C->>TC: POST /projects/{id}/chat/sessions/{sid}/messages {content}
    TC->>DB: Check session OPEN and message_count < 50
    TC->>RT: answer(versionId, history, question, mode=TEST)
    opt the configuration has skills
        RT->>AI: complete(skill router prompt: question + skill names and whenToUse, json)
        AI-->>RT: {skillKey or null}
    end
    RT->>KS: search(versionId, question, skillKey, top_k=8)
    KS->>EMB: embed([question])
    KS->>DB: Cosine search on document_chunks of the version's documents
    KS-->>RT: chunks with document names
    RT->>AI: complete(answer prompt: rules + instructions + skill + sample answers + handoff rules + actions + chunks + last 10 turns, json)
    AI-->>RT: {type: action, actionKey, parameters} or {type: answer, ...}
    loop while type is action, at most 2 actions
        RT->>RT: Check actionKey and parameters
        RT->>RT: TEST mode - take the action's mockResponse (no HTTP call)
        RT->>AI: complete(same prompt + action result, json)
        AI-->>RT: next action or answer
    end
    opt answer names a handoffKey
        RT->>RT: Replace the text with the rule's handoff message
    end
    RT-->>TC: AgentAnswer
    TC->>DB: Insert USER and AGENT messages, message_count + 1
    TC-->>C: 201 {answer, citations, handoff, actions}
```

*Figure 5.1: Test chat. The runtime steps and the JSON protocol are defined in [architecture.md](architecture.md), Section 5.1. Platform processing (everything except the model calls) must finish in under 10 seconds (Vision Document, Section 6.2).*

## 6. Resolve a Violation Report
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor M as Client or Builder
    actor A as Admin
    participant ADM as admin
    participant PRO as proposals
    participant WAL as wallet

    M->>ADM: POST /projects/{id}/reports {reason, description}
    ADM->>PRO: require_member, open_dispute(projectId)
    PRO->>PRO: Save status_before_dispute, status DISPUTED
    ADM-->>M: 201 {report OPEN}
    A->>ADM: POST /admin/reports/{id}/resolve {resolution, note}
    ADM->>PRO: resolve_dispute(projectId, resolution)
    alt RELEASE
        PRO->>WAL: EscrowService.release
    else REFUND
        PRO->>WAL: EscrowService.refund
    else DISMISS
        PRO->>PRO: Restore status_before_dispute
    end
    ADM->>ADM: Report RESOLVED
    ADM-->>A: 200 {report}
```

*Figure 6.1: An administrator decides what happens to the held funds.*

## 7. Visitor Chats With a Hosted Agent
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

```mermaid
sequenceDiagram
    actor V as Visitor
    participant W as widget.js / public page
    participant DEL as delivery
    participant RT as agents.AgentRuntime
    participant NET as shared/net.py
    participant API as Business API
    participant WAL as wallet.UsageService
    participant DB as Database

    V->>W: Open link, or click the chat button on the client's website
    W->>DEL: GET /public/agents/{publicKey}
    DEL-->>W: name, welcome message, available
    W->>DEL: POST /public/agents/{publicKey}/conversations {channel, parentOrigin}
    DEL->>DB: Insert conversation with token hash
    DEL-->>W: conversationId, conversationToken (kept in localStorage)
    V->>W: Ask a question
    W->>DEL: POST .../conversations/{cid}/messages + X-Conversation-Token
    DEL->>DB: Check token, ACTIVE, message_count < 50, daily limits
    DEL->>WAL: can_pay(clientId, price)
    alt any check fails
        DEL->>DB: Set last_issue for the client
        DEL-->>W: 409 DEPLOYMENT_UNAVAILABLE
        W-->>V: "This assistant is temporarily unavailable."
    else all checks pass
        DEL->>RT: answer(versionId, history, question, mode=LIVE)
        Note over RT: Skill routing, retrieval and the answer step as in Figure 5.1
        loop while the model returns an action, at most 2 actions
            RT->>NET: request(action, validated parameters)
            NET->>NET: HTTPS only, resolve DNS, block private IPs, timeouts, 5 MB limit
            NET->>API: HTTPS request
            API-->>NET: response
            NET-->>RT: result (or "unavailable" on failure)
            RT->>RT: Repeat the answer step with the result
        end
        RT-->>DEL: AgentAnswer
        DEL->>DB: BEGIN, lock deployment row, re-check daily limits
        DEL->>WAL: charge_answer(clientId, projectId, price)
        WAL->>DB: Client USAGE_CHARGE, platform USAGE_REVENUE
        DEL->>DB: Insert USER and AGENT messages, update counters, COMMIT
        DEL-->>W: 201 {answer, citations, handoff}
        W-->>V: Show the answer
    end
```

*Figure 7.1: A visitor chats with a hosted agent. The model and API calls happen before the database transaction, so no rows stay locked while waiting. If the charge fails at the end (for example, the balance changed), the answer is discarded and the visitor gets the same "unavailable" message.*
