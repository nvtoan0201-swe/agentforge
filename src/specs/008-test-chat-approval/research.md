# Research: Knowledge-grounded Test Chat and Approval

## R1 - Session start and domain events
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Use the latest version for new sessions and the stored version for existing history. Start a session under the project row lock exposed through an owner-reviewed ProjectService interface if needed. Submission, approval and cancellation already lock the project. This prevents a session being created behind an event handler that has just closed old sessions. The session stores the version UUID, but the response exposes the version number. Use an owner-reviewed AgentService version-number lookup for the version IDs in a session list. Event handlers run in the publisher's transaction and must be idempotent. Close every open session with a different version on `AgentVersionSubmitted` and all open sessions on `ProjectClosed`. Revision requests do not themselves have a session-closing event.

## R2 - Message transaction boundaries
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Use a short read transaction to verify access and materialize complete question–answer turns. Use a separate write transaction for the locked session validation and persistence. No session row lock or testchat transaction may cross the model call. Auth must also release its read transaction before inference on the send route. The existing runtime accepts a SQLAlchemy session and uses it for version and knowledge reads. Audit the boundary with the Agents owner so those reads do not leave a transaction open during external AI calls. Keep the public runtime entry point, or coordinate any required change with that owner. Test the 49-to-50 race and closure during inference with deterministic synchronization.

## R3 - Board and test discovery
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

The TestChat board shows a chat panel and a right-side notes card. The onboarding brief separately describes a session list and a Notes tab. Confirm their integration with the design owner before AF-77 implementation under the UI guide. The API reports a handoff flag and does not identify a recipient. Use only returned information for the handoff indicator. Vitest currently discovers tests under `frontend/tests/`, so place AF-77 tests in `frontend/tests/modules/testchat/` for the existing runner.

## R4 - Stable history
> Performed by: _ | Reviewed by: Dương Văn Phước | Edited by: _

Allocate the exchange timestamp after taking the session lock. Order messages by exchange time with explicit USER-before-AGENT ordering for the two rows of one exchange. Use a deterministic final tie-breaker. Always scope session lookup by both session ID and project ID, including the locked write lookup. Notes page oldest-first with a stable secondary sort.
