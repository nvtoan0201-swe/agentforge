# TC-008-12 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 23:20. `main` at `c86a148`, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`. The backend was restarted with `AI_API_KEY` set to a wrong value in its environment (the key in `.env` was not changed). Steps followed in the browser as `client2@agentforge.test` on the test chat page, in the open session left by TC-008-08 (49 of 50 messages left).

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Question: "How much does a check-up cost?"

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- The page showed "The AI service is not available. Please try again. Your message was not counted." under the conversation, and "That reply failed — not counted." next to the messages left.
- The message box still held "How much does a check-up cost?".
- The header still showed "49 of 50 messages left".
- Backend log: the provider answered `401 Unauthorized`, `app.shared.ai.live` logged "AI provider refused the call: AuthenticationError", and `POST .../messages` returned `502 Bad Gateway`.
- After reloading the page, the conversation held only the TC-008-08 question and answer, and the header showed "49 of 50 messages left".

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. "The AI service is not available. Please try again. Your message was not counted." is shown | Met |
| 2. The question stays in the input | Met |
| 3. Messages left are unchanged | Met: 49 of 50 before and after |
| 4. After reload the question is not in the conversation | Met |

Status: **Pass**.
