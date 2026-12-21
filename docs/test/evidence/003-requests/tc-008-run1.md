# TC-003-08 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:35. `main` at `c86a148` with the BUG-003-02 fix in the working tree, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. For step 1 the backend was started with the environment variable `AI_API_KEY=wrong-key-for-tc-003-08`, which overrides `src/backend/.env`; for step 4 it was restarted without it.

## Steps and output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Before step 1, My requests showed 9 requests.

1. Sent the need of TC-003-01. Backend log:

   ```text
   POST https://api.xiaomimimo.com/v1/chat/completions "HTTP/1.1 401 Unauthorized"
   WARNING app.shared.ai.live: AI provider refused the call: AuthenticationError
   "POST /api/v1/requests HTTP/1.1" 502 Bad Gateway
   ```

2. The page showed "The AI could not finish", "The AI service is not available. Please try again." and **Try again**. The need was still in the input.
3. Stopped the backend and started it again with the key from `.env`.
4. The first click on **Try again** happened before the backend accepted connections; the request failed with `net::ERR_CONNECTION_REFUSED` and the page showed "We could not reach the AI service. Check your connection and try again." with **Try again**. The second click sent the need: `follow-up-questions prompt_tokens=173 completion_tokens=260`, `POST /api/v1/requests` 201. Three questions appeared:
   1. Will only customers use the assistant, or should staff also use it to answer queries faster?
   2. Are your FAQ and price list single files (PDF or spreadsheet) that you update often, and should the assistant answer only from them?
   3. When should the assistant hand a conversation over to a person — for custom cake orders, complaints, or delivery problems — and how should it pass the contact details?

After step 4, My requests showed 10 requests; the new one is "Untitled draft", status Draft.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Error text and **Try again** at step 2 | Met |
| 2. The need is still on screen | Met |
| 3. No request created by the failed call | Met: 9 before, and the failed calls created none |
| 4. After step 4 the questions appear and exactly one new `DRAFT` exists | Met: 10 after step 4 |

Status: **Pass**.
