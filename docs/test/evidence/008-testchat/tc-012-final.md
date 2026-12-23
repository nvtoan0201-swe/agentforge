# TC-008-12 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:23. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, with a wrong `AI_API_KEY` set only in the backend's process environment. Followed on the test chat page as `client2@agentforge.test`, in a new session, in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "How much does a check-up cost?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- `POST .../messages` returned `502`.
- The page showed "The AI service is not available. Please try again. Your message was not counted."
- The input still held the question.
- The header showed "50 of 50 messages left" before and after the question.
- After a reload the question was not in the conversation and the header still showed "50 of 50 messages left".

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The error text is shown | Met |
| 2. The question stays in the input | Met |
| 3. Messages left are unchanged | Met |
| 4. After reload the question is not in the conversation | Met |

Status: **Pass**.
