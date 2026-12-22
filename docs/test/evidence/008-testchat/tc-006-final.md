# TC-008-06 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:25. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`. Test agent of [agent-setup.md](agent-setup.md), version 1. Followed on the test chat page as `client2@agentforge.test`, in a new session, in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "Is my booking B-2041 confirmed?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Answer: "Yes, your booking B-2041 is confirmed for 22 December 2026 at 09:30."

- **Skill label:** Skill: booking-status
- **Handoff note:** none
- **Sources:** none
- **Action card:** Action used: booking-lookup (mock), `{"date": "2026-12-22", "time": "09:30", "status": "CONFIRMED", "bookingNumber": "B-2041"}`
- **Messages left:** 50 of 50 messages left, then 49 of 50 messages left

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Card "Action used: booking-lookup (mock)" with `CONFIRMED`, `2026-12-22`, `09:30` | Met |
| 2. The answer says confirmed for 22 December 2026 at 9:30 | Met |
| 3. Label "Skill: booking-status" | Met |

Status: **Pass**.
