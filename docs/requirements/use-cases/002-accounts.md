# Accounts and Profiles Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering

**Project Assignment:** PA3-2026

<!-- AF-63. IDs and names follow docs/onboarding/pa3-common.md Section 3. -->

## Revision History
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 30/10/2026 | Nguyễn Văn Toàn | chore: establish platform design and foundation |
| 1.1 | 06/11/2026 | Nguyễn Văn Toàn | fix: connect requests and proposals and fix review findings before PA3 |
| 1.2 | 11/11/2026 | Dương Văn Phước | docs: expand accounts and request use-case specifications (AF-63) |
| 1.3 | 11/11/2026 | Nguyễn Thế Phát | docs: add UI prototype screenshots for 002-005 and 007 use cases (AF-66) |

## Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

This document specifies the 12 fixed use cases of Accounts & Profiles in the PA3 format. Guest is the unauthenticated actor (called Visitor in the earlier table); User is the general signed-in actor specialized by Client, Builder and Administrator. The model is [use-case-model.md](use-case-model.md). Administrator screens stay in group 007; UC-002-11 and UC-002-12 are included System behaviors, not new UI screens.

The [permission matrix](../../analysis-and-design/auth-and-permissions.md), [state machines](../../analysis-and-design/state-machines.md), [data model](../../analysis-and-design/data-model.md) and [API conventions](../../analysis-and-design/api-conventions.md) take precedence over sample board content. Basic flows describe the required observable behavior, not a claim that every prototype state has been captured. Prototype images are reserved for M3 under AF-66.

The server enforces role and ownership checks. Expired access credentials trigger one renewal attempt; failed renewal leads to Sign in, and a blocked account is signed out. Network failure is distinct from validation failure: an operation whose response was lost may already have committed. The API does not reveal email existence through sign-in or reset-link responses; registration may return AUTH_EMAIL_TAKEN.

## UC-002-01 Register
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-01

**Actors:** Primary: Guest. Secondary: none.

**Description:** The Guest creates a Client or Builder account so they can use the marketplace. Registration also starts a signed-in session; becoming a Builder does not grant approval to accept marketplace work.

**Relationships:** Includes UC-004-01 (Create user wallet).

**Preconditions:**

1. The Guest is not signed in and can open the registration form.

**Basic Flow:**

1. The Guest opens Register from the authentication screen.
2. The system shows display name, email, password and the Client/Builder role choice.
3. The Guest enters the details, chooses one permitted role and submits the form.
4. The system validates the inputs, creates the account and includes UC-004-01 to create its empty simulated wallet.
5. The system signs the Guest in and opens the Client home or, for a Builder, the builder-profile editor.
6. The use case ends.

**Alternative Flows:**

- **A1 – Invalid registration data** (at step 4): an email, password, display name or role is invalid.
  1. The system shows `VALIDATION_FAILED` beside the invalid fields. The Guest corrects them; no account or wallet is created.
  2. The use case resumes at step 3.

- **A2 – Email already registered** (at step 4): the normalized email is already in use, including a concurrent registration.
  1. The system returns `AUTH_EMAIL_TAKEN` and shows an email error without creating another account. The Guest chooses another email or follows Sign in.
  2. The use case ends.

- **A3 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A4 – Repeated submit** (at step 3): the Guest clicks submit while the first request is pending.
  1. The interface disables further submission while waiting. If a later request repeats an already registered email, it follows A2.
  2. The use case resumes at step 4.

- **A5 – Abandon registration** (at step 3): the Guest leaves before submitting.
  1. The system creates no account from unsubmitted fields.
  2. The use case ends.

- **A6 – Network or server failure** (at step 4): the registration fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** One active account, one empty simulated wallet and one authenticated session exist. A Builder has not yet created or obtained approval of a builder profile.
- **Failure:** Invalid or duplicate data creates no new account. If a response is lost after commit, the account may already exist; the Guest reconciles by signing in or recovering access.

**Special Requirements:** Email is normalized case-insensitively and is at most 254 characters. Display name is 2–80 characters. Password is 8–128 characters with at least one letter and one digit. Only CLIENT and BUILDER may be selected; ADMIN is provisioned separately. Registration is limited to 10 requests/minute/IP. Authentication material is not included in prototypes or document examples.

**Prototype:**

Screens captured from the running application.

![Step 2 - Registration form](prototypes/002/uc-002-01-02-register-form.png)
*Figure 002-01-1: The Create account form with role selection, display name, `.test` email, and masked password (basic flow, steps 2–3).*

![Step 5 - Client home after registration](prototypes/002/uc-002-01-05-client-home.png)
*Figure 002-01-2: After registering as a Client, the session starts on Projects with a zero-balance simulated wallet created by UC-004-01 (basic flow, step 5).*

![Step 5 - Builder profile setup after registration](prototypes/002/uc-002-01-05-builder-profile-setup.png)
*Figure 002-01-3: After registering as a Builder, the session opens My builder profile so the builder can submit their profile for approval (basic flow, step 5).*

![A1 - Invalid registration fields](prototypes/002/uc-002-01-a1-validation-errors.png)
*Figure 002-01-4: Invalid display name, email, and password show field-level validation messages without creating an account (alternative flow A1).*

![A2 - Email already registered](prototypes/002/uc-002-01-a2-email-taken.png)
*Figure 002-01-5: Submitting an email that is already in use shows the `AUTH_EMAIL_TAKEN` error on the email field (alternative flow A2).*

![A3 - Registration rate limit reached](prototypes/002/uc-002-01-a3-rate-limited.png)
*Figure 002-01-6: Exceeding the registration rate limit displays the `RATE_LIMITED` banner without automatic retries (alternative flow A3).*

## UC-002-02 Sign in
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-02

**Actors:** Primary: Guest. Secondary: none.

**Description:** The Guest signs in to an existing account and opens the part of AgentForge permitted for their role. Authentication failures do not reveal whether an email exists or whether a guess was correct during a lock.

**Relationships:** None.

**Preconditions:**

1. The Guest can open Sign in.

**Basic Flow:**

1. The Guest opens Sign in.
2. The system displays the email and password fields.
3. The Guest enters their credentials and chooses Sign in.
4. The system verifies the credentials and account status and establishes a session.
5. The system opens the permitted destination for the account role or a permitted internal destination the Guest originally requested.
6. The use case ends.

**Alternative Flows:**

- **A1 – Missing or malformed input** (at step 4): the submitted fields do not satisfy the input schema.
  1. The system shows `VALIDATION_FAILED` and lets the Guest correct the fields.
  2. The use case resumes at step 3.

- **A2 – Unknown email or wrong password** (at step 4): the credentials are not valid.
  1. The system shows the same `AUTH_INVALID_CREDENTIALS` response for both cases. No session is established; failed attempts on a known account contribute to the documented failure window.
  2. The use case resumes at step 3.

- **A3 – Account temporarily locked** (at step 4): the failure threshold has been reached and the lock is active.
  1. Every attempt, including one with the correct password, receives `AUTH_INVALID_CREDENTIALS`. Attempts during the lock do not extend it. The Guest waits for the lock to expire before restarting Sign in.
  2. The use case ends.

- **A4 – Account blocked** (at step 4): the correct password is supplied for a blocked account that is not temporarily locked.
  1. The system returns `USER_BLOCKED` and does not establish a session.
  2. The use case ends.

- **A5 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A6 – Repeated or abandoned submit** (at step 3): the Guest submits again while waiting or leaves the form.
  1. The interface prevents another in-flight submit. Leaving before submission creates no session; leaving after sending a valid request does not guarantee that authentication was cancelled.
  2. The use case ends.

- **A7 – Network or server failure** (at step 4): the sign-in fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The account is authenticated, its failed-sign-in state is reset, and the permitted destination is shown.
- **Failure:** No authenticated session is granted for rejected credentials, an active lock or a blocked account.

**Special Requirements:** Five failures in a 15-minute window lock the account for 15 minutes. Access tokens last 15 minutes by default; refresh sessions last 7 days by default and use a protected cookie. Passwords and tokens must not appear in the specification screenshots. Limit: 10 sign-in requests/minute/IP. A pending Builder may sign in but still cannot browse requests or submit proposals.

**Prototype:**

Screens captured from the running application.

![Step 2 - Sign-in form](prototypes/002/uc-002-02-02-sign-in-form.png)
*Figure 002-02-1: The Sign in form with `.test` email, masked password, and Forgot password? link (basic flow, steps 2–3).*

![Step 5 - Authenticated workspace](prototypes/002/uc-002-02-05-signed-in-workspace.png)
*Figure 002-02-2: Valid credentials establish a session and open the permitted workspace for the user's role (basic flow, step 5).*

![A1 - Sign-in validation errors](prototypes/002/uc-002-02-a1-validation-errors.png)
*Figure 002-02-3: Malformed email or empty password prevents submission and shows inline validation errors (alternative flow A1).*

![A2 - Invalid credentials or locked account](prototypes/002/uc-002-02-a2-invalid-credentials.png)
*Figure 002-02-4: Unknown email, wrong password, or active lock returns the same generic `AUTH_INVALID_CREDENTIALS` message (alternative flows A2 and A3).*

![A4 - Blocked account refused](prototypes/002/uc-002-02-a4-user-blocked.png)
*Figure 002-02-5: Signing in with a blocked account displays the `USER_BLOCKED` notice and establishes no session (alternative flow A4).*

![A5 - Sign-in rate limit reached](prototypes/002/uc-002-02-a5-rate-limited.png)
*Figure 002-02-6: Exceeding the sign-in rate limit displays the `RATE_LIMITED` error banner (alternative flow A5).*

## UC-002-03 Reload session
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-03

**Actors:** Primary: User. Secondary: none.

**Description:** The User reopens or reloads AgentForge and continues a valid session without typing credentials again. The same recovery is used once when a protected request reports an expired access token.

**Relationships:** Includes UC-002-04 (Rotate session).

**Preconditions:**

1. The browser opens AgentForge or a protected operation has returned `TOKEN_EXPIRED`.
2. For the success path, a valid refresh cookie is available.

**Basic Flow:**

1. The User opens or reloads AgentForge.
2. The system shows a loading state while attempting session restoration.
3. The system includes UC-002-04 to renew the session.
4. The system restores the User and permitted navigation; when renewal followed an expired request, it retries that original request once.
5. The use case ends.

**Alternative Flows:**

- **A1 – No usable refresh session** (at step 3): the cookie is missing, expired, revoked or reused.
  1. UC-002-04 returns `AUTH_REFRESH_INVALID`. The system clears the local session and opens Sign in instead of exposing protected content.
  2. The use case ends.

- **A2 – Account blocked** (at step 3): the account was blocked after the earlier sign-in.
  1. The system handles `USER_BLOCKED`, clears the local session and opens Sign in with the blocked-account message.
  2. The use case ends.

- **A3 – Concurrent renewal** (at step 3): another refresh already used the same refresh credential.
  1. Only one rotation can consume the original credential. A reused credential follows UC-002-04, A2; the system does not keep retrying the old credential.
  2. The use case ends.

- **A4 – Network or server failure** (at step 3): the session restoration fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** A renewed session is active and the permitted screen or retried request is available.
- **Failure:** Protected content is not treated as authenticated after failed restoration; a new sign-in may be required.

**Special Requirements:** Access credentials remain in frontend memory, not localStorage. Refresh cookies are HttpOnly, SameSite=Strict and Secure except for the documented localhost development exception. Restoration is automatic and has no separate form.

**Prototype:**

Screens captured from the running application.

![Step 2 - Restoring session loading state](prototypes/002/uc-002-03-02-loading-session.png)
*Figure 002-03-1: Reloading the application shows a loading state while `POST /auth/refresh` attempts session renewal (basic flow, step 2).*

![Step 4 - Protected screen restored](prototypes/002/uc-002-03-04-session-restored.png)
*Figure 002-03-2: Once the refresh cookie is rotated, the user's session and requested My requests screen are restored (basic flow, step 4).*

![A1 - Missing or invalid refresh session](prototypes/002/uc-002-03-a1-refresh-invalid.png)
*Figure 002-03-3: When no valid refresh session exists (`AUTH_REFRESH_INVALID`), protected content is withheld and Sign in opens (alternative flow A1).*

## UC-002-04 Rotate session
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-04

**Actors:** Primary: User (automatic session renewal). Secondary: none.

**Description:** The system replaces a valid refresh session so the User can continue. Each refresh credential can be consumed only once; reuse invalidates the account's refresh sessions.

**Relationships:** Included by UC-002-03 (Reload session).

**Preconditions:**

1. UC-002-03 is restoring a session.
2. For success, the refresh credential exists, is unexpired and has not been consumed, and the account is active.

**Basic Flow:**

1. The system receives the renewal attempt initiated by UC-002-03.
2. The system verifies that the presented session belongs to an active account and can still be renewed.
3. The system consumes the old refresh credential and issues a replacement session atomically.
4. The system returns control to UC-002-03.
5. The use case ends.

**Alternative Flows:**

- **A1 – Missing, unknown or expired credential** (at step 2): the renewal credential is absent, unknown or expired.
  1. The system returns `AUTH_REFRESH_INVALID`; the caller opens Sign in.
  2. The use case ends.

- **A2 – Credential already consumed** (at step 2): the presented credential was revoked or used by an earlier rotation.
  1. The system revokes every refresh session for that account and returns `AUTH_REFRESH_INVALID`. A new sign-in is required.
  2. The use case ends.

- **A3 – Blocked account** (at step 2): the account is blocked.
  1. The system revokes its refresh sessions and returns `USER_BLOCKED`.
  2. The use case ends.

- **A4 – Concurrent renewal** (at step 3): two attempts try to consume one credential.
  1. The system serializes the attempts. The second detects reuse and follows A2 rather than issuing a second independent replacement.
  2. The use case ends.

- **A5 – Network or server failure** (at step 3): the session renewal fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The previous refresh credential is revoked and linked to one replacement; the caller receives a new access credential.
- **Failure:** Invalid renewal grants no new session. Reuse revokes all account refresh sessions; already issued access credentials are governed by their remaining lifetime and account checks.

**Special Requirements:** Access lifetime defaults to 15 minutes and refresh lifetime to 7 days. Only refresh-credential hashes are retained. An uncertain network response after rotation can require a fresh sign-in rather than replaying the old credential.

**Prototype:**

No screen of its own; it runs inside UC-002-03 (see the prototype there).

## UC-002-05 Sign out
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-05

**Actors:** Primary: User. Secondary: none.

**Description:** The User ends the current browser's refresh session and leaves authenticated screens. Other independent refresh sessions are not revoked by an ordinary sign-out.

**Relationships:** None.

**Preconditions:**

1. The User is using the application; the current browser may hold a refresh cookie.

**Basic Flow:**

1. The User opens the avatar menu and chooses Sign out.
2. The system revokes the current refresh session if it is usable and clears its cookie.
3. The system clears local authenticated state and shows Sign in.
4. The use case ends.

**Alternative Flows:**

- **A1 – Already signed out** (at step 2): the refresh cookie is missing, unknown or already revoked.
  1. The user-facing result remains signed out and no session is created. The HTTP-status discrepancy is recorded in Source Notes below.
  2. The use case ends.

- **A2 – Network or server failure** (at step 2): the sign-out fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The current refresh session is revoked and the browser is signed out.
- **Failure:** If the request cannot be confirmed, the interface must not assert server-side revocation; an already issued access credential can remain usable until expiry.

**Special Requirements:** Access credentials can last up to the configured 15-minute lifetime after server sign-out; sign-out does not claim immediate revocation of every access credential. No standalone sign-out page is required.

**Prototype:**

Screens captured from the running application.

![Step 1 - Avatar menu with Sign out](prototypes/002/uc-002-05-01-avatar-menu-sign-out.png)
*Figure 002-05-1: Opening the avatar menu exposes Account, Wallet, and Sign out (basic flow, step 1).*

![Step 3 - Signed-out Sign in screen](prototypes/002/uc-002-05-03-signed-out-sign-in.png)
*Figure 002-05-2: Choosing Sign out clears local authenticated state and returns the browser to Sign in (basic flow, step 3).*

## UC-002-06 Request password reset
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-06

**Actors:** Primary: Guest. Secondary: none.

**Description:** The Guest requests a reset link without learning whether the submitted email belongs to an account. The MVP documents a development-only link-delivery flow, not a production email service.

**Relationships:** None.

**Preconditions:**

1. The Guest can open Forgot password.

**Basic Flow:**

1. The Guest selects Forgot password from Sign in.
2. The system shows an email field and Send reset link.
3. The Guest enters their email and submits.
4. The system accepts the request and displays the same generic confirmation whether or not an account exists.
5. For an existing account, the documented development environment generates a reset link for use in UC-002-07; its delivery limitation is recorded in Source Notes.
6. The use case ends.

**Alternative Flows:**

- **A1 – Invalid email input** (at step 4): the email is malformed or outside the input limit.
  1. The system shows `VALIDATION_FAILED`; the Guest corrects the email.
  2. The use case resumes at step 3.

- **A2 – Unknown email** (at step 4): the email is not registered.
  1. The system returns the same acceptance response and confirmation as for an existing account. No usable reset link is generated.
  2. The use case ends.

- **A3 – Another reset already requested** (at step 4): an earlier unused reset link exists.
  1. The system invalidates earlier usable reset links and creates a new one. Only the latest usable link can be accepted.
  2. The use case ends.

- **A4 – Rate limit reached** (at step 4): the endpoint refuses another attempt with `RATE_LIMITED`.
  1. The system shows the limit message. The actor waits before explicitly retrying; the interface does not loop automatically.
  2. The use case ends.

- **A5 – Leave the form** (at step 3): the Guest leaves before submitting.
  1. The system creates no reset request from unsubmitted input.
  2. The use case ends.

- **A6 – Network or server failure** (at step 4): the reset-link request fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The same generic confirmation is visible; an existing account has a new usable reset link and older usable links are revoked.
- **Failure:** Invalid input creates no usable reset credential. A missing response does not prove that no reset link was generated.

**Special Requirements:** An accepted request returns 204 for both existing and unknown emails. Reset links expire after 30 minutes. The endpoint permits 10 requests/minute/IP. No real reset link, email address or token may be placed in documentation images.

**Prototype:**

Screens captured from the running application.

![Step 2 - Forgot password form](prototypes/002/uc-002-06-02-forgot-password-form.png)
*Figure 002-06-1: The Forgot your password? screen showing the email input and Send reset link button (basic flow, steps 2–3).*

![Step 4 - Generic reset-link confirmation](prototypes/002/uc-002-06-04-reset-link-confirmation.png)
*Figure 002-06-2: Submitting an email shows the same generic Check for your reset link confirmation whether or not the account exists (basic flow, step 4; alternative flow A2).*

![A1 - Malformed email rejected](prototypes/002/uc-002-06-a1-invalid-email.png)
*Figure 002-06-3: A malformed email address shows an inline validation error without submitting the reset request (alternative flow A1).*

![A4 - Reset request rate limit reached](prototypes/002/uc-002-06-a4-rate-limited.png)
*Figure 002-06-4: Exceeding the forgot-password rate limit shows the `RATE_LIMITED` error alert (alternative flow A4).*

## UC-002-07 Reset password
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-07

**Actors:** Primary: Guest. Secondary: none.

**Description:** The Guest sets a new password using a valid reset link and then signs in normally. Consuming a reset link invalidates earlier refresh sessions and prevents the link from being used again.

**Relationships:** None.

**Preconditions:**

1. The Guest has opened a reset link; the success path requires an unused, unrevoked, unexpired link.

**Basic Flow:**

1. The Guest opens the full reset link.
2. The system displays the new-password and confirmation fields.
3. The Guest enters matching valid passwords and chooses Update password.
4. The system validates the link and new password, changes the password, consumes the link and revokes account refresh sessions.
5. The system shows the success state and a Sign in action.
6. The Guest continues to Sign in using the new password.
7. The use case ends.

**Alternative Flows:**

- **A1 – Missing reset link data** (at step 2): the URL has no reset credential.
  1. The system shows Missing reset token and offers Request a new reset link; it does not submit a password change.
  2. The use case ends.

- **A2 – Passwords do not match** (at step 3): the confirmation differs from the new password.
  1. The interface highlights the confirmation field and sends no reset operation.
  2. The use case resumes at step 3.

- **A3 – Password fails validation** (at step 4): the password does not meet the password policy.
  1. The system shows `VALIDATION_FAILED` and keeps the reset form available for correction.
  2. The use case resumes at step 3.

- **A4 – Invalid or consumed link** (at step 4): the link is unknown, revoked, expired or already used.
  1. The system returns `AUTH_RESET_TOKEN_INVALID`, changes no password through this attempt and offers a fresh reset-link request.
  2. The use case ends.

- **A5 – Concurrent or repeated reset** (at step 4): another request has already consumed the same link.
  1. Only one reset can consume it. The later request follows A4; the interface also disables resubmission while a request is pending.
  2. The use case ends.

- **A6 – Abandon reset** (at step 3): the Guest leaves before submitting.
  1. The password is unchanged and the link remains subject to its original expiry.
  2. The use case ends.

- **A7 – Network or server failure** (at step 4): the password reset fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The new password is stored securely, the reset link is used, other usable reset links and all refresh sessions are revoked, and no automatic sign-in is performed.
- **Failure:** A rejected reset leaves the password unchanged. With a lost success response, the Guest may need to try Sign in with the new password rather than reuse a consumed link.

**Special Requirements:** Password policy is 8–128 characters, at least one letter and one digit; the reset lifetime is 30 minutes. Revoking refresh sessions does not claim instantaneous expiry of existing access credentials.

**Prototype:**

Screens captured from the running application.

![Step 2 - Reset password form](prototypes/002/uc-002-07-02-reset-password-form.png)
*Figure 002-07-1: Opening a reset link displays the masked New password and Confirm new password fields (basic flow, steps 2–3).*

![Step 5 - Password reset complete](prototypes/002/uc-002-07-05-password-reset-complete.png)
*Figure 002-07-2: After updating the password, the confirmation state directs the user to Sign in without signing them in automatically (basic flow, step 5).*

![A1 - Missing reset token](prototypes/002/uc-002-07-a1-missing-reset-token.png)
*Figure 002-07-3: Opening `/reset-password` without a token shows Missing reset token and offers Request a new reset link (alternative flow A1).*

![A2 - Password confirmation mismatch](prototypes/002/uc-002-07-a2-password-mismatch.png)
*Figure 002-07-4: Mismatched confirmation input highlights Confirm new password locally without sending a reset call (alternative flow A2).*

![A4 - Invalid or expired reset link](prototypes/002/uc-002-07-a4-invalid-reset-token.png)
*Figure 002-07-5: A consumed, expired, or invalid reset link shows the `AUTH_RESET_TOKEN_INVALID` state with a link to request a fresh reset link (alternative flow A4).*

## UC-002-08 Maintain account
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-08

**Actors:** Primary: User. Secondary: none.

**Description:** The User reads and updates their own account settings. The supported changes are display name and password; email, role and account status are not editable through this use case.

**Relationships:** None.

**Preconditions:**

1. The User is signed in with an active account.

**Basic Flow:**

1. The User opens Account settings from the avatar menu.
2. The system shows their account details and the profile and password forms.
3. The User edits the display name and chooses Save display name.
4. The system validates and saves the name and displays the updated value with confirmation.
5. The use case ends.

**Alternative Flows:**

- **A1 – Change password instead** (at step 3): the User chooses the password form.
  1. The User supplies the current password and a valid new password and chooses Change password.
  2. The system verifies the current password, saves the new one, clears failed-login state and revokes all refresh sessions. It displays confirmation; a subsequent refresh requires sign-in.
  3. The use case ends.

- **A2 – Invalid fields** (at step 4): a name or password is invalid, no change is supplied, or only one required password field is supplied.
  1. The system shows `VALIDATION_FAILED` and saves none of the submitted change. The User corrects the fields.
  2. The use case resumes at step 3.

- **A3 – Incorrect current password** (at step 4): the password-change alternative supplies a wrong current password.
  1. The system shows `AUTH_INVALID_CREDENTIALS` on the current-password field and makes no submitted change.
  2. The use case resumes at step 3.

- **A4 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A5 – Wrong role** (at step 2): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A6 – Abandon or repeat submit** (at step 3): the User leaves without saving or submits while saving is pending.
  1. Unsubmitted changes are not saved; pending submission is disabled. A later repeated valid name update does not create another account.
  2. The use case ends.

- **A7 – Network or server failure** (at step 4): the account update fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The supported submitted account change is saved; password changes revoke all refresh sessions.
- **Failure:** Validation or credential failure leaves submitted account changes unapplied; an uncertain transport result requires reloading before repeating the change.

**Special Requirements:** Display name is 2–80 characters. A password change requires both current and new password; the new password uses the registration password policy. The frontend copy about other sessions is narrower than actual refresh revocation; see Source Notes.

**Prototype:**

Screens captured from the running application.

![Step 2 - Account settings overview](prototypes/002/uc-002-08-02-account-settings.png)
*Figure 002-08-1: Account settings showing the read-only account summary, display-name form, and password-change form (basic flow, step 2).*

![Step 4 - Display name saved](prototypes/002/uc-002-08-04-display-name-saved.png)
*Figure 002-08-2: Saving an updated display name refreshes the account header and shows the Display name updated toast (basic flow, step 4).*

![A1 - Password changed](prototypes/002/uc-002-08-a1-password-changed.png)
*Figure 002-08-3: Changing the password through the password form resets the fields and displays the confirmation toast (alternative flow A1).*

![A3 - Wrong current password](prototypes/002/uc-002-08-a3-wrong-current-password.png)
*Figure 002-08-4: Supplying an incorrect current password displays `AUTH_INVALID_CREDENTIALS` under Current password without changing the account (alternative flow A3).*

## UC-002-09 Create or edit builder profile
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-09

**Actors:** Primary: Builder. Secondary: none.

**Description:** The Builder creates or updates a profile describing their skills and portfolio so clients can evaluate their work. A newly created or revised rejected profile waits for administrator approval.

**Relationships:** None.

**Preconditions:**

1. The Builder is signed in and active; profile approval is not required to edit their own profile.

**Basic Flow:**

1. The Builder opens My builder profile.
2. The system shows the existing profile or an empty profile form with headline, bio, skills and portfolio fields.
3. The Builder enters or changes the profile and chooses Save profile.
4. The system validates and saves the profile and displays its current approval status.
5. The use case ends.

**Alternative Flows:**

- **A1 – Invalid profile** (at step 4): required fields are empty, limits are exceeded or a portfolio URL is invalid.
  1. The system shows `VALIDATION_FAILED`; the profile is not partially saved.
  2. The use case resumes at step 3.

- **A2 – Rejected profile revised** (at step 4): the existing profile is REJECTED.
  1. The system stores the edits and sets the profile back to PENDING for review.
  2. The use case ends.

- **A3 – Approved profile edited** (at step 4): the existing profile is APPROVED.
  1. The system saves the changes while preserving APPROVED; editing alone does not require another approval.
  2. The use case ends.

- **A4 – Concurrent create or review** (at step 4): another save creates the profile or an administrator reviews it concurrently.
  1. The system serializes conflicting saves/review so there is one profile and applies the edit rule to the latest stored approval status. The Builder reloads to see the committed result.
  2. The use case ends.

- **A5 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A6 – Wrong role** (at step 2): the account role does not permit the requested operation.
  1. The system refuses the operation with `FORBIDDEN` and shows an access error; it does not perform a mutation.
  2. The use case ends.

- **A7 – Leave without saving** (at step 3): the Builder leaves the form before submission.
  1. The persisted profile is unchanged; unsaved edits are not assumed to be stored.
  2. The use case ends.

- **A8 – Network or server failure** (at step 4): the profile save fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** One profile is saved; new/rejected profiles are PENDING and an edited approved profile remains APPROVED.
- **Failure:** Rejected input does not create a partial profile or grant approval; an unconfirmed save requires reloading the profile.

**Special Requirements:** Headline is 1–120 characters; optional bio is at most 2,000. There are 1–20 skill tags of 1–40 characters and at most 10 portfolio items. Each portfolio item has a 1–120 character title, a 1–1,000 character description and an optional HTTPS URL of at most 500 characters. Duplicate exact skill tags are deduplicated.

**Prototype:**

Screens captured from the running application.

![Step 2 - Builder profile editor](prototypes/002/uc-002-09-02-builder-profile-form.png)
*Figure 002-09-1: The My builder profile form filled with headline, bio, skill tags, and an HTTPS portfolio item before first submission (basic flow, steps 2–3).*

![Step 4 - Builder profile saved as pending](prototypes/002/uc-002-09-04-profile-saved-pending.png)
*Figure 002-09-2: Saving a new builder profile sets its status to `Pending` for administrator review and shows the confirmation toast (basic flow, step 4).*

![A1 - Builder profile validation errors](prototypes/002/uc-002-09-a1-validation-errors.png)
*Figure 002-09-3: Missing required headline/skills or a non-HTTPS portfolio URL shows inline validation errors without saving (alternative flow A1).*

## UC-002-10 View builder profile
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-10

**Actors:** Primary: User. Secondary: none.

**Description:** The User views a permitted builder profile, including skills, portfolio and rating summary. Reviews are read through UC-009-09 rather than being a new behavior in this group.

**Relationships:** None. UC-009-09 (View reviews) is a separate related use case.

**Preconditions:**

1. The User is signed in and active.
2. The success path requires an approved profile, the Builder's own profile, or an Administrator viewer.

**Basic Flow:**

1. The User opens a builder profile from a permitted request, proposal or profile link.
2. The system checks visibility and loads the profile.
3. The system displays the builder headline, bio, skills, portfolio and available rating summary.
4. The User reads the profile and returns to their previous task.
5. The use case ends.

**Alternative Flows:**

- **A1 – Profile absent or inaccessible** (at step 2): the profile does not exist or is unapproved and the viewer is neither its owner nor an Administrator.
  1. The system displays `NOT_FOUND` without revealing hidden profile information.
  2. The use case ends.

- **A2 – Owner or Administrator views unapproved profile** (at step 2): the viewer is the owning Builder or an Administrator.
  1. The system shows the profile and its actual PENDING or REJECTED status without implying that it is approved.
  2. The use case resumes at step 3.

- **A3 – Malformed identifier** (at step 2): the supplied profile identifier is invalid.
  1. The system returns `VALIDATION_FAILED`; no profile information is exposed.
  2. The use case ends.

- **A4 – Session expired or unavailable** (at step 2): the protected operation cannot authenticate the User.
  1. For `TOKEN_EXPIRED`, the system attempts UC-002-03 once and repeats the operation only if renewal succeeds.
  2. For `UNAUTHENTICATED` or `AUTH_REFRESH_INVALID`, the system clears the session and opens Sign in; for `USER_BLOCKED`, it also shows the blocked-account message. The actor must authenticate again before restarting this use case.
  3. The use case ends.

- **A5 – Network or server failure** (at step 2): the profile load fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The permitted profile is displayed read-only; profile data is not modified.
- **Failure:** No private unapproved profile is exposed and no profile is modified.

**Special Requirements:** Only documented profile fields are asserted. Starting price, response time, live-agent counts and invitation actions shown on the board have no supporting API in this baseline and are not added as features.

**Prototype:**

Screens captured from the running application.

![Step 3 - Approved builder public profile](prototypes/002/uc-002-10-03-approved-builder-profile.png)
*Figure 002-10-1: Viewing an approved builder profile shows their headline, bio, skills, portfolio items, rating summary, and client reviews (basic flow, step 3).*

![A1 - Unapproved builder profile hidden from other users](prototypes/002/uc-002-10-a1-profile-not-found.png)
*Figure 002-10-2: A client opening an unapproved or nonexistent builder profile sees `Builder profile not found` (`NOT_FOUND`) without leaking hidden data (alternative flow A1).*

![A2 - Owning builder viewing pending profile](prototypes/002/uc-002-10-a2-pending-profile-owner-view.png)
*Figure 002-10-3: The owning builder views their own `Pending` profile with its actual status pill and Edit profile action (alternative flow A2).*

## UC-002-11 Change account status
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-11

**Actors:** Primary: System, invoked by UC-007-02. Secondary: none.

**Description:** This internal behavior applies the account-status decision made through Block or unblock user. It is not a second administrator screen.

**Relationships:** Included by UC-007-02 (Block or unblock user).

**Preconditions:**

1. The parent administrator use case has authorized the caller and selected a target account.

**Basic Flow:**

1. The system receives the authorized Block or Unblock decision from UC-007-02.
2. The system applies BLOCKED or ACTIVE to the selected account; blocking also revokes its refresh sessions.
3. The system returns the resulting account status to the parent use case.
4. The use case ends.

**Alternative Flows:**

- **A1 – Target missing** (at step 2): the selected account no longer exists.
  1. The system returns `NOT_FOUND` to UC-007-02 and applies no status change.
  2. The use case ends.

- **A2 – Repeated decision** (at step 2): the account already has the requested status.
  1. The same status is retained. Blocking still ensures its refresh sessions are revoked; unblocking does not resurrect revoked sessions.
  2. The use case ends.

- **A3 – Caller not authorized** (at step 1): the parent operation is attempted by an anonymous or non-administrator account.
  1. The parent access checks return `UNAUTHENTICATED`, `TOKEN_EXPIRED`, `USER_BLOCKED` or `FORBIDDEN` as applicable before this behavior executes.
  2. The use case ends.

- **A4 – Network or server failure** (at step 2): the account-status change fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The requested status is recorded; blocked accounts cannot use protected endpoints or renew sessions.
- **Failure:** A rejected decision changes no account status. Account blocking does not silently cancel projects or resolve disputes.

**Special Requirements:** Parent authorization is mandatory; the internal service is not a public permission bypass. Unblocking does not restore previous refresh sessions.

**Prototype:**

No screen of its own; it runs inside UC-007-02 (see the prototype there).

## UC-002-12 Change builder approval
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước, M3 - Nguyễn Thế Phát

**ID:** UC-002-12

**Actors:** Primary: System, invoked by UC-007-01. Secondary: none.

**Description:** This internal behavior records a builder approval decision made through Approve or reject builder. It does not create a new user role or a separate approval form.

**Relationships:** Included by UC-007-01 (Approve or reject builder).

**Preconditions:**

1. The parent administrator use case has authorized the caller and selected an existing builder profile.
2. Rejection applies to a PENDING profile; approval may apply to PENDING or REJECTED.

**Basic Flow:**

1. The system receives the authorized approval or rejection decision from UC-007-01.
2. The system verifies the profile and applies APPROVED or REJECTED with its review time.
3. The system returns the resulting profile to the parent use case.
4. The use case ends.

**Alternative Flows:**

- **A1 – Builder or profile missing** (at step 2): the target is absent, is not a Builder or has no builder profile.
  1. The system returns `NOT_FOUND` and records no approval decision.
  2. The use case ends.

- **A2 – Rejection conflicts with current status** (at step 2): the profile is no longer PENDING when rejection is applied.
  1. The system returns `CONFLICT`. UC-007-01 reloads the profile before another decision.
  2. The use case ends.

- **A3 – Repeated approval** (at step 2): the profile is already APPROVED.
  1. The approval status remains APPROVED. The operation does not create a second profile.
  2. The use case ends.

- **A4 – Concurrent edit or review** (at step 2): an edit and an approval decision overlap.
  1. The system serializes profile operations and applies the rules to the committed status rather than overwriting it from a stale view.
  2. The use case ends.

- **A5 – Caller not authorized** (at step 1): the parent operation is not authorized for an active Administrator.
  1. The parent access checks reject the operation before this behavior executes; no profile is changed.
  2. The use case ends.

- **A6 – Network or server failure** (at step 2): the builder review fails or no response arrives.
  1. The system displays the network error or the documented `INTERNAL_ERROR` at the point of failure, without claiming success.
  2. If the outcome of a submitted mutation is unknown, the actor reloads the relevant resource to reconcile its saved state before explicitly retrying; a lost response does not prove rollback.
  3. The use case ends.

**Postconditions:**

- **Success:** The profile approval status and review time are recorded and returned to UC-007-01.
- **Failure:** An invalid or conflicting decision grants no new approval and preserves the existing profile.

**Special Requirements:** Editing an APPROVED profile preserves approval; editing a REJECTED profile returns it to PENDING, as defined in UC-002-09. Account blocking is separate from builder approval.

**Prototype:**

No screen of its own; it runs inside UC-007-01 (see the prototype there).

## Source Notes and Pending Decisions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

The sources agree on the current generic sign-in failure behavior: a locked account receives the same AUTH_INVALID_CREDENTIALS response as wrong credentials. No separate locked-account error is specified here.

- **Reset-link delivery:** [Authentication Section 2.3](../../analysis-and-design/auth-and-permissions.md#23-password-reset) and the current implementation describe a development-only reset link written to a backend log; there is no email provider. This conflicts with the repository rule against logging tokens. **TODO: M1 to confirm a safe development delivery mechanism and reconcile the design/security rule.** The use cases do not promise production email delivery or include an actual reset link.
- **Password-change session copy:** AccountPage says that other sessions were signed out, but UserService revokes all refresh sessions, including the current one; issued access credentials retain their normal lifetime. UC-002-08 describes the actual revocation behavior. **TODO: M1/M3 to align the UI wording and intended current-session behavior.**
- **Sign-out without a cookie:** the OpenAPI logout responses include 401, but the merged logout implementation returns 204 when the cookie is absent or unknown. UC-002-05 specifies the common signed-out user outcome without choosing a new HTTP contract. **TODO: M1 to reconcile the declared response with the idempotent implementation.**
- **Board-only settings:** photo upload, shop name, notification/language controls and builder invitation/commercial metrics are not supported by the current API, as recorded in [UI Design Section 7](../../analysis-and-design/ui-design/README.md#7-board-content-without-an-api-yet). They are not inserted into these specifications. Prototype screenshots remain to be supplied by their assigned owner.

## Traceability
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-002-01 | `POST /auth/register` | New `users` row: `ACTIVE`; builder profile remains absent until created | `UserRegistered` | `TC-002-001`, `TC-002-002`, `TC-002-003`, `TC-002-016` |
| UC-002-02, UC-002-03, UC-002-04, UC-002-05 | `/auth/login`, `/auth/refresh`, `/auth/logout` | Session and account lock changes | None | `TC-002-004` through `TC-002-010` |
| UC-002-06, UC-002-07 | `/auth/forgot-password`, `/auth/reset-password` | Reset-token use and session revocation | None | `TC-002-011` through `TC-002-013` |
| UC-002-08 | `GET /users/me`, `PATCH /users/me` | Active user remains active | None | `TC-002-014` |
| UC-002-09, UC-002-12 | `PUT /builders/me/profile`, `BuilderService.set_approval` | `PENDING`, `APPROVED`, `REJECTED` | None | `TC-002-015`, `TC-002-018` |
| UC-002-10 | `GET /builders/{userId}` | Approval visibility | None | `TC-002-016` |
| UC-002-11 | `UserService.block_user`, `UserService.unblock_user` | `ACTIVE`, `BLOCKED` | None | `TC-002-007`, `TC-002-019` |
