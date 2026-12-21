# TC-008-03 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 23:18 to 23:19. `main` at `c86a148`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`. Test agent of [agent-setup.md](agent-setup.md) submitted as version 1 by `builder1@agentforge.test`. The question was sent as `client2@agentforge.test` in a new test session, as the same `POST /projects/{projectId}/chat/sessions/{sessionId}/messages` request the test chat page sends; the fields below are the ones the page shows (answer, skill label, Sources, action card, handoff note).

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "Are you open on Saturday afternoon?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Answer: "No, we are open on Saturday mornings only, from 8:00 to 12:00. We are closed on Sunday."

- **Skill label:** Skill: hours-and-prices
- **Handoff note:** none
- **Sources (1):**
  - `clinic-faq.md`, part 0: "Bright Smile Dental Clinic FAQ Opening hours: Monday to Friday from 8:00 to 17:00, Saturday from 8:00 to 12:00. The clinic is closed on Sunday. Prices: a check-up costs 150,000 VND. Teeth cleaning costs 300,000 VND. Teeth whitening costs 2,500,000 VND. Address: 25 Nguyen Hue Street, District 1, Ho C"
- **Actions:** none
- **Messages used:** 0 of 50 before, 1 after

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Label "Skill: hours-and-prices" | Met |
| 2. Saturday is 8:00 to 12:00, so closed in the afternoon | Met |
| 3. Sources lists `clinic-faq.md` | Met |

Status: **Pass**.
