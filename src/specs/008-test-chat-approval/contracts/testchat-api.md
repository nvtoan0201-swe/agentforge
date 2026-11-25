# Contract: Test Chat and Approval

## Operations
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

The [OpenAPI TestChat operations and schemas](../../../../docs/analysis-and-design/api/openapi.yaml) are authoritative. Paths below follow `/api/v1/projects/{projectId}`.

| Method and path | Who | Input | Success |
|---|---|---|---|
| GET /chat/sessions | Client member | — | 200, data array of ChatSession |
| POST /chat/sessions | Client member | — | 201, data ChatSession for the latest version |
| GET /chat/sessions/{sessionId}/messages | Client member | — | 200, data array of ChatMessage in chronological order |
| POST /chat/sessions/{sessionId}/messages | Client member | content, 1–2,000 characters | 201, data ChatMessage for the agent's answer |
| POST /approve | Client member | — | 200, data Project |
| POST /request-changes | Client member | feedback, 1–2,000 characters | 200, data Project |
| GET /notes | Project member, administrator | page and pageSize | 200, data array of ProjectNote and PageMeta |
| POST /notes | Project member | content, 1–2,000 characters | 201, data ProjectNote |

## Response Details
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

- `ChatSession` has `id`, `projectId`, `versionNo`, `status`, `messageCount`, `messageLimit` (50), and `createdAt`.
- `ChatMessage` has `id`, `role`, `content`, `skillKey`, `citations`, `actions`, `handoff`, and `createdAt`. Citations include `documentId`, `fileName`, `chunkIndex`, and `excerpt`. Actions include `actionKey` and `mockResponse`.
- `ProjectNote` has `id`, `author` as UserSummary, `content`, and `createdAt`.

## Errors
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Apply the standard error envelope and authorization dependencies. Wrong role returns `FORBIDDEN`. Missing or inaccessible projects and sessions return `NOT_FOUND`. Invalid input returns `VALIDATION_FAILED`. Conflict codes include `AGENT_NO_VERSION`, `PROJECT_INVALID_STATE`, `CHAT_SESSION_CLOSED`, `CHAT_MESSAGE_LIMIT`, `ESCROW_NOT_HELD`, and `REVISION_LIMIT_REACHED`. Sending can also return `RATE_LIMITED`, `AI_PROVIDER_ERROR` or `AI_PROVIDER_TIMEOUT`.
