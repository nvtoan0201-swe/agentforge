# TC-003-02 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Item | Value |
|---|---|
| Date | 21/12/2026, 22:11 |
| Code | `main` at `c86a148`, clean seeded database |
| AI | `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1` |
| Account | `client1@agentforge.test`, continuing the draft of TC-003-01 |
| Provider usage | `task=brief prompt_tokens=348 completion_tokens=369` (backend log) |

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Answers to the three questions of [TC-003-01](tc-001-run1.md), in order:

1. Our customers and walk-in visitors.
2. Our FAQ page and the 2026 price list.
3. When a customer complains or wants a custom cake, hand over to Lan.

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The page showed "Drafting your brief..." and then "The AI could not finish" with "The AI service is not available. Please try again." and **Try again**. No brief appeared; the answers stayed on screen. The backend log shows that the provider answered with 200 and the API then returned 502:

```text
POST https://api.xiaomimimo.com/v1/chat/completions "HTTP/1.1 200 OK"
app.shared.ai.live: AI call: task=brief prompt_tokens=348 completion_tokens=369
"POST /api/v1/requests/cfec7655-fd2f-45de-af86-07396c3298b2/answers HTTP/1.1" 502 Bad Gateway
```

**Try again** was not clicked, to keep the provider cost low.

## Cause
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The reply that failed in the app is not logged. To see why, the same brief prompt with the same need, questions and answers was sent once more through the app's own `get_chat_model()` and `prompts.brief_messages()` (`completion_tokens=533`, below the 800-token limit). The reply was the expected object `{"suggestedTitle": ..., "brief": {...}}` without the final closing `}`: it ended with `...a handover summary to Lan"]}`.

`extract_first_json_object` in `src/backend/app/shared/ai/json_output.py` could not decode the outer object, moved to the next `{` and returned the inner `brief` object. Because a dict came back, `LiveChatModel.complete` did not send the repair request. `_generate_brief` in `src/backend/app/modules/requests/service.py` then found no `suggestedTitle` and raised `AI_PROVIDER_ERROR`, which the API returns as 502. Nothing is logged at that point, so the log shows a successful call followed by a 502.

The content of that second reply was usable: a title, a goal naming the bakery, the FAQ and the 2026 price list, 3 required documents, 12 sample questions about hours, prices and delivery, a scope, and 7 out-of-scope items including complaints handed to Lan.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Non-empty Title, Goal and Scope | Not met: no brief was shown |
| 2. Sample questions about hours, prices or delivery | Not met |
| 3. Documents to prepare names the FAQ or the price list | Not met |
| 4. The request is still `DRAFT` | Met: My requests shows it as Draft |

Status: **Fail**. Bug: BUG-003-02 (AF-117).

## Retest after the fix
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Run at 22:25 on 21/12/2026 with the BUG-003-02 change to `extract_first_json_object` in the working tree, same database, model and account. The saved draft has no **Try again**, so TC-003-01 and TC-003-02 were repeated from `/requests/new` with the same need and answers. Usage: `follow-up-questions prompt_tokens=173 completion_tokens=174`, then `brief prompt_tokens=333 completion_tokens=401`; `POST .../answers` returned 200.

This time the model sent valid JSON on the first call, so the repair path added by the fix was not used. That path is covered by `test_does_not_return_an_inner_object_of_an_unclosed_object` in `src/backend/tests/shared/ai/test_json_output.py`.

Questions:

1. Who will use the assistant: customers on the website, or also your staff?
2. Which FAQ and price list files or web pages should it use, and how will you keep them updated?
3. When should the assistant hand the conversation to a human, such as for complaints, custom cake orders, or payments?

Brief shown with "Brief ready" and status "Ready to publish":

- **Title:** Website Customer Assistant for District 1 Bakery
- **Goal:** Build a website chat assistant for the bakery that answers customers and walk-in visitors using the bakery's FAQ page and 2026 price list, covering opening hours, cake prices, and delivery information, and hands the conversation to Lan when a customer complains or requests a custom cake.
- **Scope:** An assistant embedded on the bakery's website that reads answers only from the FAQ page and 2026 price list; responds to customers about opening hours, cake prices, and delivery; detects complaints or custom cake requests and transfers the conversation to Lan with context; supports English and Vietnamese if needed for District 1 customers.
- **Documents to prepare (4):** FAQ page content or file; 2026 price list; Delivery policy details (zones, fees, timing); Contact and handover details for Lan.
- **Sample questions (10):** What are your opening hours?; Do you open on public holidays?; How much does a 1kg chocolate cake cost?; What cakes are on the 2026 price list?; How much is delivery, and which areas do you deliver to?; How long does it take to get a cake delivered?; Do you take custom cake orders?; I want to complain about my order.; Can I order a cake for tomorrow morning?; Do you offer same-day delivery?
- **Out of scope (6):** Placing or processing orders or payments; Creating, editing, or quoting custom cake designs and prices; Answering complaints directly instead of handing over to Lan; Inventing prices, hours, or delivery details not present in the FAQ or price list; Managing inventory, bookings, or staff schedules; Answering questions unrelated to hours, prices, and delivery.

| Criterion | Result |
|---|---|
| 1. Non-empty Title, Goal and Scope | Met |
| 2. Sample questions about hours, prices or delivery | Met: 8 of the 10 |
| 3. Documents to prepare names the FAQ or the price list | Met: both |
| 4. The request is still `DRAFT` | Met: not published, "Ready to publish" |

Retest status: **Pass**. BUG-003-02 stays `Open` until the fix is merged, then `Verified` after the final run passes.
