# TC-008-06 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 23:18 to 23:19. `main` at `c86a148`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`. Test agent of [agent-setup.md](agent-setup.md) submitted as version 1 by `builder1@agentforge.test`. The question was sent as `client2@agentforge.test` in a new test session, as the same `POST /projects/{projectId}/chat/sessions/{sessionId}/messages` request the test chat page sends; the fields below are the ones the page shows (answer, skill label, Sources, action card, handoff note).

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "Is my booking B-2041 confirmed?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Answer: "Yes, your booking B-2041 is confirmed. It is on 2026-12-22 at 09:30."

- **Skill label:** Skill: booking-status
- **Handoff note:** none
- **Sources:** none
- **Action used:** `booking-lookup` (mock), result `{"date": "2026-12-22", "time": "09:30", "status": "CONFIRMED", "bookingNumber": "B-2041"}`
- **Messages used:** 0 of 50 before, 1 after

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Action card `booking-lookup` (mock) with `CONFIRMED`, `2026-12-22`, `09:30` | Met |
| 2. The answer says confirmed for 22 December 2026 at 9:30 | Met |
| 3. Label "Skill: booking-status" | Met |

Status: **Pass**. The answer has no Sources; the facts come from the mock response.
