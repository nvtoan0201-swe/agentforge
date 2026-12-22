# TC-008-03 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:24. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`. Test agent of [agent-setup.md](agent-setup.md), version 1. Followed on the test chat page as `client2@agentforge.test`, in a new session, in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "Are you open on Saturday afternoon?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Answer: "No, we're open on Saturday from 8:00 to 12:00 only, so we're closed in the afternoon. On weekdays we're open until 17:00."

- **Skill label:** Skill: hours-and-prices
- **Handoff note:** none
- **Sources (1):**
  - clinic-faq.md · Passage 1: "Bright Smile Dental Clinic FAQ Opening hours: Monday to Friday from 8:00 to 17:00, Saturday from 8:00 to 12:00. The clinic is closed on Sunday. Prices: a check-up costs 150,000 VND. Teeth cleaning costs 300,000 VND. Teeth whitening costs 2,500,000 VND. Address: 25 Nguyen Hue Street, District 1, Ho C"
- **Action card:** none
- **Messages left:** 50 of 50 messages left, then 49 of 50 messages left

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Label "Skill: hours-and-prices" | Met |
| 2. Saturday is 8:00 to 12:00, closed in the afternoon | Met |
| 3. Sources lists `clinic-faq.md` | Met |

Status: **Pass**.
