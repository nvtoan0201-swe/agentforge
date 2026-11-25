# Data Model: Hosted Agents, Package Download and Reviews (009)

The four tables of `delivery` follow `docs/analysis-and-design/data-model.md` Section 3.7. The only addition of this feature is the two token columns on `visitor_messages` (research R5), which this pull request also writes into Section 3.7. `delivery` reads and writes only these tables; everything else goes through other modules' services (constitution VI).

## Entity relationships

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

```mermaid
erDiagram
    deployments ||--o{ visitor_conversations : "receives"
    visitor_conversations ||--o{ visitor_messages : "contains"
    deployments {
        uuid id PK
        uuid project_id "unique, FK projects"
        uuid agent_version_id "FK agent_versions"
        uuid client_id "FK users"
        text public_key "unique"
        text status "ACTIVE or PAUSED"
        text welcome_message
        text_array allowed_origins
        int daily_message_limit
        int answers_today
        date usage_date
        int total_answers
        bigint total_charged_cents
        text last_issue "nullable"
        timestamptz last_issue_at "nullable"
    }
    visitor_conversations {
        uuid id PK
        uuid deployment_id FK
        text token_hash "unique"
        text channel "LINK or WIDGET"
        text parent_origin "nullable"
        int message_count
        boolean handoff_requested
        timestamptz last_message_at
    }
    visitor_messages {
        uuid id PK
        uuid conversation_id FK
        text role "USER or AGENT"
        text content
        text skill_key "nullable"
        jsonb citations
        jsonb actions
        boolean handoff
        bigint charged_cents "nullable"
        int prompt_tokens "nullable, new"
        int completion_tokens "nullable, new"
    }
    reviews {
        uuid id PK
        uuid project_id FK
        uuid reviewer_id FK
        uuid reviewee_id FK
        int rating
        text comment "nullable"
    }
```

*Figure 1: Tables of `delivery`. Foreign keys to `projects`, `agent_versions` and `users` point to other modules' tables and are never read by `delivery`.*

Every table also has `created_at` and, where rows change, `updated_at` (data-model.md Section 1).

## deployments

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Column | Rule |
|---|---|
| `project_id` | Unique: one hosted agent per approved project |
| `agent_version_id` | The approved version; never changes |
| `client_id` | The wallet that pays for answers |
| `public_key` | Unique; `agt_` + 22 URL-safe characters (about 130 bits); replaced by rotate-key |
| `status` | `CHECK (status IN ('ACTIVE','PAUSED'))`; starts `ACTIVE` |
| `welcome_message` | 1 to 300 characters; default "Hi! How can I help you?" |
| `allowed_origins` | Up to 10 values matching `^https://[a-z0-9.-]+(:[0-9]+)?$`; empty means any website |
| `daily_message_limit` | 1 to `min(HOSTED_MAX_DAILY_LIMIT, 1000)`; `min(200, HOSTED_MAX_DAILY_LIMIT)` at creation (research R15) |
| `answers_today`, `usage_date` | Answers counted on `usage_date` (UTC); read as 0 when `usage_date` is not today |
| `total_answers`, `total_charged_cents` | Since creation; integer cents |
| `last_issue` | `CHECK (last_issue IN ('OUT_OF_CREDIT','DAILY_LIMIT','GLOBAL_LIMIT'))` or null; cleared by the next successful answer |

State transitions (state-machines.md Section 7):

| From | To | Event | Who |
|---|---|---|---|
| none | `ACTIVE` | `ProjectApproved` | System (handler in `delivery/events.py`) |
| `ACTIVE` | `PAUSED` | Pause | Client |
| `PAUSED` | `ACTIVE` | Resume | Client |
| any | same | Rotate key (new `public_key`) | Client |

Running out of credit or reaching a limit never changes `status`; it only sets `last_issue`.

## visitor_conversations

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Column | Rule |
|---|---|
| `token_hash` | SHA-256 (hex) of a 256-bit random token; unique; the token itself is never stored |
| `channel` | `CHECK (channel IN ('LINK','WIDGET'))` |
| `parent_origin` | Origin reported by the widget; null for the link |
| `message_count` | Visitor messages; at most 50, re-checked under a row lock on this conversation before an answer is stored (research R2) |
| `handoff_requested` | Set when a handoff rule fires in any answer |
| `last_message_at` | Updated with every stored answer |

Index `(deployment_id, last_message_at DESC)` serves the client's list, newest first.

## visitor_messages

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Column | Rule |
|---|---|
| `role` | `CHECK (role IN ('USER','AGENT'))` |
| `content` | Visitor messages: 1 to 2,000 characters |
| `citations` | `[{documentId, fileName, chunkIndex, excerpt}]` |
| `actions` | `[{actionKey, ok}]`; the response body of a live action is **not** stored; not returned by any endpoint, because `VisitorMessage` in `openapi.yaml` has no `actions` field (research R16) |
| `charged_cents` | On `AGENT` rows: the price charged for this answer |
| `prompt_tokens`, `completion_tokens` | **New.** On `AGENT` rows: sums over all model calls of the answer; null when the provider reports no usage, and on `USER` rows |

Index `(conversation_id, created_at)` serves the messages of one conversation in order. A USER row and its AGENT row are always inserted in the same transaction (research R2).

## reviews

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Column | Rule |
|---|---|
| `rating` | `CHECK (rating BETWEEN 1 AND 5)` |
| `comment` | Null or up to 1,000 characters |
| `(project_id, reviewer_id)` | Unique: one review per member per project; a duplicate insert maps to `REVIEW_ALREADY_SUBMITTED` |
| `reviewee_id` | The other member of the project |

Index `(reviewee_id, created_at DESC)` serves the reviews of a user, newest first. Every foreign key of the four tables is indexed (data-model.md Section 1).

## Data read through other modules

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Need | Service call | Owner |
|---|---|---|
| Membership, client and builder of a project, status `APPROVED` | `ProjectService.require_member`, `get_project` | `proposals` |
| Approved version and its configuration | `AgentService.get_latest_version`, `get_version` | `agents` |
| Answer a visitor question | `AgentRuntime.answer(..., mode="LIVE")` | `agents` |
| Package files and index | `AgentService.get_document_files`, `get_knowledge_chunks` (new, research R6) | `agents` |
| Pay for an answer | `UsageService.can_pay`, `charge_answer` | `wallet` |
| Reviewer and reviewee names | `UserService.get_users` | `accounts` |
| Builder average rating | `UserService.record_rating` | `accounts` |

## Migration

> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

One Alembic migration, message `delivery: create deployments, conversations and reviews`, creates the four tables with the checks, unique constraints and indexes above, including `prompt_tokens` and `completion_tokens`. It is the first task of phase AF-78 and is merged on its own so that AF-79 and AF-81 can build on it.
