# TC-003-01 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Item | Value |
|---|---|
| Date | 21/12/2026, 22:11 |
| Code | `main` at `c86a148`, clean seeded database |
| AI | `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1` |
| Account | `client1@agentforge.test` |
| Provider usage | `task=follow-up-questions prompt_tokens=173 completion_tokens=155` (backend log) |

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need sent on `/requests/new`:

> We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list.

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The chat showed "Step 2 of 3" and the first question; the brief panel listed all three with "Waiting for your answer":

1. Who will use this assistant — only customers visiting your website, or also your staff for internal questions?
2. Which exact documents should it answer from: a single FAQ file, the current price list, or both, and how often are they updated?
3. When should the assistant hand over to a human — for example, for cake orders, complaints, or delivery issues it can't resolve?

`POST /api/v1/requests` returned 201. My requests went from 2 to 3 rows; the new row is "Untitled draft", status Draft.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Two or three questions, one at a time | Met: three questions; the chat shows one at a time |
| 2. Each question is in English | Met |
| 3. Each question asks about something the need leaves open | Met: users, update frequency of the documents, handoff. Question 2 repeats the FAQ and price list from the need but asks which of them and how often they change, which the need does not say |
| 4. A `DRAFT` request exists in My requests | Met |

Status: **Pass**.
