# Accounts and Profiles Use Cases

## Scope
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

This document defines the use cases implemented by feature `002`. It describes user-visible behaviour and links each rule to the fixed API, permission, state and test contracts. The detailed field definitions remain in `docs/analysis-and-design/api/openapi.yaml` and `docs/analysis-and-design/data-model.md`.

## Actors and Rules
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Actor | Responsibility |
|---|---|
| Visitor | Registers, signs in and requests a password reset. |
| Client or Builder | Maintains an account and an authenticated session. |
| Builder | Maintains a builder profile and portfolio. |
| Administrator | Changes account status and builder approval through the accounts service; administrator screens belong to feature 007. |
| System | Issues tokens, rotates sessions, sends reset links to the development log and publishes `UserRegistered`. |

The API never reveals whether an email is registered through a login or password-reset response. Ownership checks that fail return `NOT_FOUND` unless the permission matrix explicitly requires `FORBIDDEN`. Failed-sign-in state uses one 15-minute window plus a lock deadline; all timestamps are evaluated in UTC.

## Use Cases
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| ID | Actor | Trigger | Preconditions | Successful outcome | Failure and alternative flow |
|---|---|---|---|---|---|
| UC-002-01 Register | Visitor | Submits email, password, display name and role | Email is unused; role is `CLIENT` or `BUILDER`; password and display name satisfy validation | Account is created as `ACTIVE`, `UserRegistered` is published once and the user receives an authenticated session | Duplicate email returns `AUTH_EMAIL_TAKEN`; weak input returns `VALIDATION_FAILED` |
| UC-002-02 Sign in | Visitor | Submits email and password | Account exists and valid credentials are supplied | Failed-login count resets, access token is returned and refresh cookie is set | Wrong credentials and unknown emails always return the same error, including for locked accounts; valid credentials expose `USER_BLOCKED` or `AUTH_ACCOUNT_LOCKED` according to account state |
| UC-002-03 Reload session | Signed-in user | Opens or reloads the application | A valid refresh cookie exists | The client obtains a new access token; when the access token expired, the shared client refreshes once | Invalid or reused refresh token clears the session and returns `AUTH_REFRESH_INVALID` |
| UC-002-04 Rotate session | Signed-in user | Calls refresh | Current refresh token has not been revoked or reused | Token is rotated, the old token is revoked and linked through `replaced_by_id` | Reusing a revoked token revokes every refresh token for the user |
| UC-002-05 Sign out | Signed-in user | Calls logout | A refresh cookie is present | Current refresh token is revoked and the cookie is cleared | A missing or already revoked token produces no usable session |
| UC-002-06 Request password reset | Visitor | Submits an email address | None | The response is always `204`; for an existing account, older unused reset tokens are revoked and a new 30-minute token is created | The response does not reveal whether the account exists |
| UC-002-07 Reset password | Visitor | Submits a valid reset token and new password | Token is unused and not expired; password satisfies validation | Password changes, token is marked used and all refresh tokens are revoked | Invalid, expired or used token returns `AUTH_RESET_TOKEN_INVALID` |
| UC-002-08 Maintain account | Signed-in user | Views or updates own account, changes password | User is authenticated and active | Display name or password is updated; a password change requires the current password and revokes other sessions | Wrong current password or invalid input returns the documented error |
| UC-002-09 Create or edit builder profile | Builder | Saves profile fields | User has role `BUILDER` | A new or rejected profile becomes `PENDING`; an approved profile keeps `APPROVED` | Invalid skills, portfolio or text lengths return validation errors |
| UC-002-10 View builder profile | Signed-in user | Opens a builder profile | Viewer is authenticated | Approved profile, skills, portfolio and rating are returned | A client cannot view an unapproved profile; an inaccessible profile returns `NOT_FOUND` |
| UC-002-11 Change account status | Administrator | Blocks or unblocks a user through the service | Caller is an administrator | User status changes; blocking revokes all refresh tokens | Invalid target or missing user returns `NOT_FOUND` |
| UC-002-12 Change builder approval | Administrator | Approves or rejects a builder through the service | Caller is an administrator and target has a builder profile | Approval status and review time are updated | Missing profile or invalid target returns `NOT_FOUND` |

## Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-002-01 | `POST /auth/register` | New `users` row: `ACTIVE`; builder profile remains absent until created | `UserRegistered` | `TC-002-001`, `TC-002-002`, `TC-002-003`, `TC-002-016` |
| UC-002-02, UC-002-03, UC-002-04, UC-002-05 | `/auth/login`, `/auth/refresh`, `/auth/logout` | Session and account lock changes | None | `TC-002-004` through `TC-002-010` |
| UC-002-06, UC-002-07 | `/auth/forgot-password`, `/auth/reset-password` | Reset-token use and session revocation | None | `TC-002-011` through `TC-002-013` |
| UC-002-08 | `GET /users/me`, `PATCH /users/me` | Active user remains active | None | `TC-002-014` |
| UC-002-09, UC-002-12 | `PUT /builders/me/profile`, `BuilderService.set_approval` | `PENDING`, `APPROVED`, `REJECTED` | None | `TC-002-015`, `TC-002-018` |
| UC-002-10 | `GET /builders/{userId}` | Approval visibility | None | `TC-002-016` |
| UC-002-11 | `UserService.block_user`, `UserService.unblock_user` | `ACTIVE`, `BLOCKED` | None | `TC-002-007`, `TC-002-019` |
