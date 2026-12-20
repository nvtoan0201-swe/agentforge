# Accounts and Profiles Test Plan

## Revision History
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |

## Scope and Evidence
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

This plan covers backend rules, API behaviour, session security and frontend error states for feature `002`. Every case maps to the use cases in `docs/requirements/use-cases/002-accounts.md`. Tests use the fake AI mode where application startup requires it; authentication tests never call an external provider.

## Test Data and Preconditions
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| Alias | Source | Required initial state |
|---|---|---|
| `user.client_owner` | Shared seed fixture | `CLIENT`, `ACTIVE`, no builder profile |
| `user.client_other` | Shared seed fixture | `CLIENT`, `ACTIVE` |
| `user.builder_approved` | Shared seed fixture | `BUILDER`, `ACTIVE`, profile `APPROVED` |
| `user.builder_pending` | Shared seed fixture | `BUILDER`, `ACTIVE`, profile `PENDING` |
| `user.admin` | Shared seed fixture | `ADMIN`, `ACTIVE` |
| `scenario.blocked_user` | Created by the test | `BLOCKED` with at least one valid refresh token |
| `scenario.lock_user` | Created by the test | Active account whose failed-login window is controlled by the test clock |

The test database is migrated and cleaned between tests. A helper resolves each logical alias to the ID created by the current test; tests do not depend on fixed UUID values.

## Test Cases
> Performed by: M1 - Nguyễn Văn Toàn | Reviewed by: M2 - Dương Văn Phước | Edited by: M1 - Nguyễn Văn Toàn

| ID | Level | Given | When | Then |
|---|---|---|---|---|
| TC-002-001 | API | A visitor supplies valid client registration data | Registers | Response contains a client account and access token; refresh cookie is set |
| TC-002-002 | API | An account already uses the submitted email in different case | Another visitor registers | Response is `AUTH_EMAIL_TAKEN`; no second user is created |
| TC-002-003 | API | Password is shorter than 8 characters or has no letter or number | Visitor registers | Response is `VALIDATION_FAILED`; no user is created |
| TC-002-004 | API | An active account has valid credentials | Signs in | Failed-login count is zero; access token and refresh cookie are returned |
| TC-002-005 | API | A nonexistent email and an existing email use a wrong password | Each signs in | Both return the same `AUTH_INVALID_CREDENTIALS` response shape and status |
| TC-002-006 | Unit/API | An active account reaches five failed sign-ins in 15 minutes | Attempts more wrong passwords, then tries the correct password while locked | Every wrong-password response is `AUTH_INVALID_CREDENTIALS`; further wrong attempts do not extend the lock; the correct password while locked also returns `AUTH_INVALID_CREDENTIALS` |
| TC-002-007 | Security | A user becomes `BLOCKED` while holding a valid access token | Calls a protected endpoint | Response is `USER_BLOCKED`; all refresh tokens are revoked |
| TC-002-008 | API | A valid unrevoked refresh cookie exists | Calls refresh once | A new refresh token replaces the old one; `replaced_by_id` links current and previous token |
| TC-002-009 | Security | A rotated refresh token is presented again | Calls refresh with the old token | Response is `AUTH_REFRESH_INVALID`; every refresh token for that user is revoked |
| TC-002-010 | API | A valid refresh cookie exists | Calls logout | Current token is revoked and the cookie is cleared |
| TC-002-011 | API | One email belongs to an account and another does not | Requests password reset for both | Both return `204`; only the known account gets a new hashed reset token |
| TC-002-012 | Unit/API | A reset token is expired, used or unknown | Submits reset-password | Response is `AUTH_RESET_TOKEN_INVALID`; password remains unchanged |
| TC-002-013 | Security | A user has several refresh tokens and a valid reset token | Resets password | Every refresh token is revoked; the reset token is marked used |
| TC-002-014 | API | An authenticated user provides the correct current password | Changes password | Password hash changes and sessions other than the documented result are invalidated |
| TC-002-015 | Unit | Builder profiles are in `PENDING`, `APPROVED` and `REJECTED` states | Each valid profile is edited | New and rejected profiles become `PENDING`; approved profile remains `APPROVED` |
| TC-002-016 | API/Security | Approved and pending builder profiles exist | A client views each profile | Approved profile is returned; pending profile returns `NOT_FOUND` |
| TC-002-017 | Event | A valid registration transaction succeeds | Registration completes | `UserRegistered` is published exactly once with matching user ID and role |
| TC-002-018 | Unit | Administrator approves or rejects a pending builder | Service method runs | Approval status and `reviewed_at` update; unrelated user data is unchanged |
| TC-002-019 | API | User A and User B own accounts | User A attempts to update User B | Target cannot be selected through the endpoint and User B remains unchanged |
| TC-002-020 | Frontend | The API returns each documented authentication error | User submits the corresponding form | Form errors match error codes; access token is not persisted in local storage |
| TC-002-021 | Frontend | Access token expires while the page reloads | Application initializes | Shared client refreshes once and retries the request without redirecting a valid session |
| TC-002-022 | Unit | A failed-login window is at least 15 minutes old, or an existing lock has expired | The next sign-in is evaluated | Stored failure count, window start and lock time are cleared before the attempt; a new failure starts a fresh window |
| TC-002-023 | Concurrency | An account has four recorded failures and five wrong-password requests arrive concurrently | The requests compete for the user row lock | Exactly one failure reaches the threshold and sets the lock; no request signs in and no extra attempt is lost in a read-modify-write race |
| TC-002-024 | Concurrency | Two requests present the same active refresh token | Both attempt rotation concurrently | Exactly one rotates the token; the other is evaluated against the revoked token and follows the documented reuse-revocation rule |
| TC-002-025 | Concurrency | Two forgot-password requests or two reset submissions use the same account/token concurrently | Both requests run against separate sessions | The user lock leaves exactly one usable reset token; the token lock lets exactly one reset succeed and the other returns `AUTH_RESET_TOKEN_INVALID` |
| TC-002-026 | API | `PATCH /users/me` receives an empty body or only one password field | Request validation runs | Response is `VALIDATION_FAILED`; account data remains unchanged |
| TC-002-027 | Concurrency | A builder edits a profile while an administrator approves or rejects it | Both transactions lock the same profile row concurrently | No field update is lost; the final status follows whichever transaction committed second and still obeys the documented profile state machine |
| TC-002-028 | Concurrency | Two reviews for the same builder are committed through `record_rating` concurrently | The rating aggregate is updated in both transactions | The final count and average include both reviews; no update is lost and no duplicate review is counted |
| TC-002-029 | Unit | Several builder IDs include duplicates and one unknown ID | `get_builder_cards` is called | Each existing builder appears once, unknown IDs are omitted without cross-module table access, and results match the single-card reads |
