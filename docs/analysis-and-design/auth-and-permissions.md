# AgentForge Authentication and Permissions

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- Authentication is implemented once in backend/app/shared/auth.py (M1) and in the accounts
     module (M3). Every other module only uses the dependencies in Section 4. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 04/11/2026 | Nguyễn Văn Toàn | feat: implement no-code agent configuration and agent runtime |
| 1.2 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.3 | 13/11/2026 | Nguyễn Văn Toàn | docs: document AI provider, AI cost and builder preview (ADR-011) |

## 1. Roles
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Role | How it is obtained | Notes |
|---|---|---|
| Guest | Not signed in | Can only register, sign in and reset a password. |
| Visitor | Anyone who opens a hosted agent's public link or widget | No account. Can only chat with that one agent through `/api/v1/public/*`, and read only the conversation whose token their browser holds. |
| `CLIENT` | Chosen at registration | Posts requests, selects builders, tests and approves agents. |
| `BUILDER` | Chosen at registration | Must create a profile and be approved by an administrator before browsing requests or sending proposals. |
| `ADMIN` | Created by the seed script only | Cannot be chosen at registration. |

A user has exactly one role. A person who wants to act as both client and builder registers two accounts with different emails.

## 2. Authentication
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

### 2.1 Credentials
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Rule | Value |
|---|---|
| Sign-in identifier | Email, case-insensitive |
| Password length | 8–128 characters, at least one letter and one digit |
| Password storage | Argon2id hash; the plain password is never stored or logged |
| Failed sign-ins | The backend records the start of a 15-minute failure window. The fifth failure in that window locks the account for 15 minutes. While locked, every sign-in attempt returns `AUTH_INVALID_CREDENTIALS`. |
| Failure-window reset | A successful sign-in, the end of the 15-minute window or the end of an active lock clears the failed-attempt count, window start and lock time. |
| Wrong email or password | Same error for both (`AUTH_INVALID_CREDENTIALS`), so emails cannot be discovered |
| Blocked users | Cannot sign in or refresh (`USER_BLOCKED`) |

### 2.2 Tokens
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Token | Format | Lifetime | Where it is kept |
|---|---|---|---|
| Access token | JWT signed with HS256 using `JWT_SECRET` | 15 minutes (`JWT_ACCESS_TTL_MINUTES`) | Frontend memory only (not `localStorage`), sent in `Authorization: Bearer` |
| Refresh token | 256-bit random string; only its SHA-256 hash is stored in `refresh_tokens` | 7 days (`JWT_REFRESH_TTL_DAYS`) | Cookie `af_refresh`: `HttpOnly`, `Secure` (except on localhost), `SameSite=Strict`, `Path=/api/v1/auth` |

Access token claims:

```json
{
  "sub": "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
  "role": "BUILDER",
  "iat": 1792742400,
  "exp": 1792743300
}
```

The token contains no email, name or other personal data. The backend reloads the user on every request, so a blocked user or a role change takes effect immediately even if an old token is still valid.

**Refresh rotation.** Every call to `POST /auth/refresh` locks the matching `refresh_tokens` row before checking it, revokes the presented token and issues a new one. If a revoked token is presented again, every refresh token of that user is revoked (reuse detection), and the user must sign in again. Concurrent refresh requests therefore cannot both rotate the same token successfully.

**Failed sign-ins.** The backend verifies the submitted password first. An unknown email is checked against a fixed dummy Argon2 hash so the response path performs comparable password work. An unknown email or wrong password always returns `AUTH_INVALID_CREDENTIALS`, including when a known account is locked. For a wrong password on a known account, the backend locks the user row. If a lock is already active, it returns the generic error without changing or extending the lock. Otherwise, the failure starts a window when none exists or the current window is at least 15 minutes old; later failures increment `failed_login_count`. Reaching five failures sets `locked_until` to 15 minutes after the current attempt but still returns the generic invalid-credentials error. The row lock serializes concurrent failures so the threshold cannot be bypassed.

For a correct password, the backend then locks the user row. An active lock still returns `AUTH_INVALID_CREDENTIALS`, so during a lock the response does not reveal whether a guess was right. Otherwise a blocked account returns `USER_BLOCKED`, and an expired lock clears all failed-login fields before a successful sign-in. `USER_BLOCKED` is reachable only after proving knowledge of the password.

Authentication writes use one lock order: `users` first, then refresh or reset-token rows. Refresh resolves the token's user without locks, locks the user, then locks and rechecks the token. Password reset resolves the token's user, locks the user, then locks and rechecks the token. Block, forgot-password and reset operations follow the same order, preventing deadlocks when they touch the same account concurrently.

Builder-profile edits and administrator approval/rejection lock the `builder_profiles` row. The later operation therefore sees the committed status and applies the state-machine rule instead of overwriting a concurrent decision from stale data.

**Sign-out** revokes the current refresh token and clears the cookie. Access tokens expire on their own within 15 minutes.

**Page reload.** Because the access token is only in memory, the frontend calls `POST /auth/refresh` when the application starts. If the cookie is valid, the user stays signed in.

### 2.3 Password Reset
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

1. The user submits an email to `POST /auth/forgot-password`. The response is always `204`, whether or not the email exists.
2. If the email exists, the backend locks the user row, sets `revoked_at` on every earlier usable reset token, then creates a 256-bit random token and stores its SHA-256 hash with an expiry of 30 minutes. This remains correct when reset requests arrive concurrently.
3. The backend sends the link `${FRONTEND_URL}/reset-password?token=<token>`. **In the MVP there is no email service**: the link is written to the backend log at `INFO` level when `APP_ENV=development`. TODO: choose an email provider if the team adds real email delivery later.
4. The user submits the token and a new password to `POST /auth/reset-password`. The backend locks the matching token row; the token must exist, be unused, not revoked and not expired.
5. The password is updated, the token is marked as used, and every refresh token of the user is revoked.

### 2.4 Registration
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

1. The user submits email, password, display name and role (`CLIENT` or `BUILDER`).
2. The backend creates the user and publishes `UserRegistered`; the `wallet` module creates an empty wallet.
3. The response is the same as a sign-in: an access token in the body and a refresh cookie.
4. A builder is then asked to create a profile, which starts in `PENDING`.

Email verification is not part of the MVP.

## 3. Permission Matrix
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Legend: ✅ allowed, **own** = only on the user's own resource, **member** = only the client or builder of the project, **approved** = only approved builders, blank = not allowed.

### 3.1 Accounts and Profiles
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Action | Endpoint | Guest | Client | Builder | Admin |
|---|---|---|---|---|---|
| Register, sign in, reset password | `POST /auth/*` | ✅ | | | |
| Refresh, sign out | `POST /auth/refresh`, `/auth/logout` | ✅ (cookie) | ✅ | ✅ | ✅ |
| View and edit own account | `GET`/`PATCH /users/me` | | ✅ | ✅ | ✅ |
| Create or edit own builder profile | `PUT /builders/me/profile` | | | ✅ | |
| View a builder profile | `GET /builders/{userId}` | | ✅ (approved builders) | ✅ (own or approved) | ✅ |

### 3.2 Requests and Proposals
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Action | Endpoint | Client | Builder | Admin |
|---|---|---|---|---|
| Create request, answer questions, edit, publish, cancel | `POST /requests`, `POST /requests/{id}/answers`, `PATCH /requests/{id}`, `POST /requests/{id}/publish`, `POST /requests/{id}/cancel` | own | | |
| List requests | `GET /requests` | own | approved (`PUBLISHED` only) | ✅ |
| View a request | `GET /requests/{id}` | own | approved (`PUBLISHED`, or assigned to the builder) | ✅ |
| Submit proposal | `POST /requests/{id}/proposals` | | approved | |
| List proposals of a request | `GET /requests/{id}/proposals` | own request | | ✅ |
| List own proposals, withdraw | `GET /proposals/mine`, `POST /proposals/{id}/withdraw` | | own | |
| Select builder | `POST /proposals/{id}/select` | own request | | |
| List and view projects | `GET /projects`, `GET /projects/{id}` | member | member | ✅ |
| Cancel project | `POST /projects/{id}/cancel` | member | | |

### 3.3 Agents, Test Chat and Delivery
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Action | Endpoint | Client | Builder | Admin |
|---|---|---|---|---|
| List or view active templates | `GET /templates`, `GET /templates/{id}` | | approved | ✅ |
| Create, edit, deactivate templates | `POST /templates`, `PATCH /templates/{id}` | | | ✅ |
| View agent draft and versions | `GET /projects/{id}/agent`, `GET /projects/{id}/agent/versions/{no}` | member (versions only) | member | ✅ |
| Edit draft, import skill, submit version | `PUT /projects/{id}/agent/draft`, `POST /projects/{id}/agent/skills/import`, `POST /projects/{id}/agent/submit` | | member | |
| Upload and list project documents | `POST`/`GET /projects/{id}/documents` | member | member | |
| Delete a project document | `DELETE /projects/{id}/documents/{docId}` | member (own uploads) | member | |
| Manage skill library | `/skills` | | own | |
| View, save or delete own AI provider key | `GET`/`PUT`/`DELETE /builders/me/ai-key` | | own (approved) | |
| Preview the draft with own AI key | `POST /projects/{id}/agent/preview` | | member | |
| Open chat session, send messages | `/projects/{id}/chat/*` | member | | |
| Approve, request changes | `POST /projects/{id}/approve`, `/request-changes` | member | | |
| Read and write project notes | `/projects/{id}/notes` | member | member | ✅ (read) |
| Download package | `GET /projects/{id}/package` | member (after approval) | | |
| Read project reviews | `GET /projects/{id}/reviews` | member | member | ✅ |
| Write review | `POST /projects/{id}/reviews` | member (after approval) | member (after approval) | |
| Read reviews of a user | `GET /users/{id}/reviews` | ✅ | ✅ | ✅ |
| View hosted agent, link, widget code and usage | `GET /projects/{id}/deployment` | member (after approval) | | |
| Pause, resume, change settings, rotate key | `PATCH /projects/{id}/deployment`, `POST /projects/{id}/deployment/rotate-key` | member | | |
| Read visitor conversations | `GET /projects/{id}/deployment/conversations/**` | member | | |

A builder's AI provider key is never returned by any endpoint, including to the builder; only its last four characters are shown. Administrators cannot read it either.

Builders cannot read visitor conversations, because they contain the client's customers' questions. Administrators do not need them for any listed task.

### 3.4 Hosted Agent Visitors
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Action | Endpoint | Visitor |
|---|---|---|
| See the agent's name, welcome message and availability | `GET /public/agents/{publicKey}` | ✅ |
| Start a conversation | `POST /public/agents/{publicKey}/conversations` | ✅ (deployment `ACTIVE`, origin allowed) |
| Send a message, read the conversation | `/public/agents/{publicKey}/conversations/{conversationId}/messages` | ✅ with the matching `X-Conversation-Token` |

### 3.5 Wallet and Administration
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Action | Endpoint | Client | Builder | Admin |
|---|---|---|---|---|
| View own wallet and transactions | `GET /wallet`, `GET /wallet/transactions` | own | own | |
| Demo top-up | `POST /wallet/top-up` | own | | |
| Report a violation | `POST /projects/{id}/reports` | member | member | |
| List builders by approval status | `GET /admin/builders` | | | ✅ |
| Approve or reject builder | `POST /admin/builders/{id}/approve`, `/reject` | | | ✅ |
| List users | `GET /admin/users` | | | ✅ |
| Block or unblock user | `POST /admin/users/{id}/block`, `/unblock` | | | ✅ |
| List and resolve reports | `GET /admin/reports`, `POST /admin/reports/{id}/resolve` | | | ✅ |
| View all transactions | `GET /admin/transactions` | | | ✅ |

## 4. Implementation Rules
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Permissions are checked in two layers.

**Layer 1: role check, in the router.** `shared/auth.py` provides FastAPI dependencies:

```python
current_user: CurrentUser = Depends(get_current_user)          # any signed-in, active user
current_user: CurrentUser = Depends(require_roles("CLIENT"))   # role check
current_user: CurrentUser = Depends(require_approved_builder)  # role BUILDER + APPROVED
```

Every endpoint that is not public must declare one of these dependencies. Public endpoints live only under `/api/v1/public/` and use `get_deployment_by_public_key` and `get_visitor_conversation` (token check) instead. A test in `shared` lists all routes and fails if a non-public route has none.

**Layer 2: ownership check, in the service.** Rules such as "own request" or "member of the project" depend on data, so the owning module's service checks them, using `ProjectService.require_member` for project resources. When the check fails, the service raises `NOT_FOUND` (Section 5.1 of [api-conventions.md](api-conventions.md)).

The frontend hides buttons and routes the user may not use, but this is only for convenience. The backend always enforces the rules.

### 4.1 Protecting Public Endpoints
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

Public endpoints spend the client's simulated money and the team's real AI budget, so they are protected in several layers:

| Threat | Protection |
|---|---|
| Guessing other agents | `publicKey` has 22 random URL-safe characters (about 130 bits). Unknown keys return `DEPLOYMENT_NOT_FOUND`. |
| Reading another visitor's conversation | Each conversation has a 256-bit random token; only its SHA-256 hash is stored. A wrong token returns `CONVERSATION_NOT_FOUND`. |
| A leaked link or widget code | The client can pause the agent or rotate the key; the old key stops working at once. |
| Someone else embedding the widget | `allowedOrigins`: the widget reports its page origin and the backend rejects origins that are not listed (`DEPLOYMENT_ORIGIN_NOT_ALLOWED`). This check is best-effort, because the origin is reported by the browser script; the limits below are the real protection. |
| Spending too much | Rate limits per conversation and per IP address ([api-conventions.md](api-conventions.md), Section 7), 50 messages per conversation, the deployment's daily limit and the platform's global daily limit. |
| Abuse of live API actions | All outbound calls go through `shared/net.py` with the Vision Document Section 6.3 rules. |

The public chat page sends no cookies and no `Authorization` header, so it cannot act as the signed-in client even when the client opens their own link.

## 5. Development Support
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

- The seed script creates one account per role (see [data-model.md](data-model.md), Section 6), so each member can work on a module before the sign-in screen exists, by calling `POST /auth/login` from Swagger UI or a REST client.
- API tests use the helper `auth_headers(role="CLIENT")` from `tests/conftest.py`, which creates a user and returns a valid `Authorization` header without going through the sign-in endpoint.
- The frontend mock server (Prism) accepts any bearer token.
