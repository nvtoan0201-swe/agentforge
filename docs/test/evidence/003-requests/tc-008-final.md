# TC-003-08 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:23. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. The backend first ran with a wrong `AI_API_KEY` set only in its process environment, then was restarted with the key of `.env`. Steps followed in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

With the wrong key:

- `POST /api/v1/requests` returned `502`.
- The page showed "The AI could not finish" with "The AI service is not available. Please try again." and **Try again**; the need was still in the input.
- The database still held 3 requests, and My requests of `client1` 2.

After restarting with the right key and clicking **Try again**, three questions appeared:

1. Which languages should the assistant reply in — Vietnamese, English, or both, since District 1 customers may be mixed?
2. In what format are your FAQ and price list kept (Word, PDF, spreadsheet), and how often do prices change so we know how updates will work?
3. When should the assistant hand over to a person — for example custom cake orders, complaints, or questions it can't answer?

My requests then listed 3 requests: one new "Untitled draft".

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The error text and **Try again** are shown | Met |
| 2. The need is still on screen | Met |
| 3. No request is created by the failed call | Met |
| 4. After Try again the questions appear and exactly one new `DRAFT` exists | Met |

Status: **Pass**.
