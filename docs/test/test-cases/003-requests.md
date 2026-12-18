# 003 AI Brief Generation Test Cases

## Scope
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

This document tests the first AI feature of AgentForge, AI brief generation, in functional group 003 (Requests). It covers UC-003-01 (Create request), UC-003-02 (Answer AI questions), UC-003-03 (Edit draft), UC-003-04 (Publish request) and UC-003-10 (Recover from AI failure), from the client's need to a published request that an approved builder can see.

- **Specifications:** [docs/requirements/use-cases/003-requests.md](../../requirements/use-cases/003-requests.md), [docs/analysis-and-design/api/openapi.yaml](../../analysis-and-design/api/openapi.yaml) (tag `requests`), the prompts in `src/backend/app/modules/requests/prompts.py` and the schemas in `src/backend/app/modules/requests/schemas.py`.
- **AI cases:** a real model does not give the same wording twice, so every `AI_MODE=live` case checks two to four criteria that must hold, never an exact text. Each live case is run twice (Run 1 and Final run); if one run misses a criterion, the case is Fail and a bug is raised.
- **Not covered here:** browsing, detail, own list and cancel (UC-003-05 to UC-003-08) are covered by the automated tests listed below and by the module-level test plan from PA3, [docs/test/003-requests-tests.md](../003-requests-tests.md). The 20-calls-per-minute AI rate limit and the malformed-output cases need a scripted model and are covered by automated tests only (`test_create_requests_are_rate_limited_without_a_partial_row`, `test_malformed_follow_up_output_does_not_create_a_request`, `test_malformed_brief_output_preserves_the_draft`).

## Test Data and Preconditions
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

- **Environment:** local stack from [docs/analysis-and-design/dev-setup.md](../../analysis-and-design/dev-setup.md), on a clean database before each run: `docker compose down -v && docker compose up -d db`, `uv run alembic upgrade head`, `uv run python scripts/seed.py`, `uv run fastapi dev app/main.py`, `npm run dev` (`http://localhost:5173`).
- **Code revision:** design baseline `3919b0e` (`main`). Run 1: `05accab` on 17/12/2026 (planned for 16/12), on a clean local database; the steps were followed in Google Chrome driven by a script kept outside the repository. Run 1 covers the `AI_MODE=fake` cases; the `AI_MODE=live` cases wait for the AI key. Final run: TODO record the commit after code freeze.
- **Browser:** latest Google Chrome; TC-003-18 uses DevTools device mode 390 × 844.
- **AI mode:**
  - `AI_MODE=live` for TC-003-01 to TC-003-07, with the key M1 provides in `src/backend/.env` (never captured in evidence).
  - TC-003-08 starts in `AI_MODE=live` with a wrong `AI_API_KEY`, then restarts the backend with the correct key.
  - `AI_MODE=fake` for every other case. The fake model always asks three fixed questions and returns a fixed brief titled "Customer support assistant".
- **Accounts** (password `SEED_PASSWORD` from `src/backend/.env`): `client1@agentforge.test` (Linh Tran, client), `builder1@agentforge.test` (An Pham, approved builder), `builder3@agentforge.test` (Chi Vo, pending builder).
- **Evidence:** for each live case, `docs/test/evidence/003-requests/tc-0xx-run1.md` and `tc-0xx-final.md` with the exact input, every follow-up question, every answer given, and the full brief (title, goal, documents to prepare, sample questions, scope, out of scope).

## Review of Generated Tests
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Generated test | Location | What it validates | Review result | Change made |
|---|---|---|---|---|
| `test_create_request_accepts_only_descriptions_of_20_to_5000_characters` | `src/backend/tests/modules/requests/test_requests_api.py` | 19 and 5,001 characters are refused with `VALIDATION_FAILED`; 20 and 5,000 are accepted | Kept | None; the boundary is also run in the UI by TC-003-09 |
| `test_only_a_client_can_create_a_request` | same file | Builders and administrators get `FORBIDDEN` on `POST /requests` | Kept | None; UI side in TC-003-17 |
| `test_create_request_uses_the_fake_model_and_returns_a_draft` | `src/backend/tests/modules/requests/test_request_service.py` | A new request is `DRAFT` with the follow-up questions of the model | Kept | None |
| `test_create_request_validates_follow_up_output_before_inserting` | same file | Wrong question counts and empty questions are refused before a row is written | Kept | None |
| `test_malformed_follow_up_output_does_not_create_a_request` | `test_requests_api.py` | Invalid question JSON returns `AI_PROVIDER_ERROR` and stores no request | Kept | None |
| `test_answer_questions_generates_the_brief` | `test_requests_api.py` | Complete answers store the answers, the brief and the suggested title; status stays `DRAFT` | Kept | None |
| `test_answer_questions_rejects_an_unanswered_question` | `test_requests_api.py` | A missing answer returns `REQUEST_QUESTIONS_UNANSWERED` | Kept | None |
| `test_answer_questions_accepts_null_and_blank_answers_as_a_business_error` | `test_request_service.py` | Blank or null answers are a business error, not a schema error | Kept | None |
| `test_answer_questions_requires_exactly_one_answer_per_question` | `test_request_service.py` | The answer count must equal the question count | Kept | None |
| `test_answer_questions_validates_brief_output_before_saving` | `test_request_service.py` | A brief that breaks the schema is refused and nothing is saved | Kept | None |
| `test_malformed_brief_output_preserves_the_draft` | `test_requests_api.py` | Invalid brief output returns `AI_PROVIDER_ERROR` and keeps the earlier draft | Kept | None |
| `test_ai_timeout_preserves_the_draft` | `test_requests_api.py` | A provider timeout returns `AI_PROVIDER_TIMEOUT` and keeps the draft | Kept | None; the UI recovery is run by TC-003-08 and TC-003-10 |
| `test_retry_after_an_ai_failure_creates_only_one_request` | `test_requests_api.py` | Retrying after a failed question call leaves exactly one request | Kept | None |
| `test_regenerating_the_brief_keeps_the_client_edited_title` | `test_requests_api.py` | A second brief does not overwrite a title the client typed | Kept | None |
| `test_answer_questions_is_draft_only` | `test_requests_api.py` | Answers on a published request are refused with `REQUEST_NOT_EDITABLE` | Kept | None |
| `test_answer_questions_does_not_let_another_client_regenerate_the_brief` | `test_requests_api.py` | Another client gets `NOT_FOUND` | Kept | None |
| `test_answer_questions_does_not_hold_the_row_lock_during_the_ai_call` | `test_request_service.py` | No row lock is held while the model drafts the brief | Kept | None |
| `test_answer_questions_discards_the_brief_when_the_draft_changed_during_the_ai_call` | `test_request_service.py` | A draft published during the AI call is not overwritten | Kept | None |
| `test_create_requests_are_rate_limited_without_a_partial_row` | `test_requests_api.py` | The 21st AI call in a minute returns `RATE_LIMITED` and writes nothing | Kept | None; not repeated manually |
| `test_owner_updates_a_draft`, `test_empty_update_is_rejected_and_changes_nothing`, `test_null_clears_title_budget_and_deadline`, `test_null_brief_and_unknown_fields_are_rejected` | `test_requests_api.py` | Draft editing rules of UC-003-03 | Kept | None; UI side in TC-003-12 to TC-003-14 |
| `test_update_rejects_a_deadline_before_tomorrow_utc`, `test_publish_rejects_a_deadline_equal_to_today_utc` | `test_requests_api.py` | The deadline must be tomorrow (UTC) or later | Kept | None; UI side in TC-003-14 |
| `test_publish_rejects_an_incomplete_draft`, `test_publish_sets_published_at_once`, `test_cannot_publish_another_clients_draft` | `test_requests_api.py` | Publication rules of UC-003-04 | Kept | None; UI side in TC-003-15 and TC-003-16 |
| `test_builder_lists_only_published_requests_in_documented_order`, `test_pending_builder_cannot_list_requests` | `test_requests_api.py` | A published request is visible to approved builders only | Kept | None; UI side in TC-003-15 |
| `test_follow_up_questions_are_three_fixed_questions`, `test_brief_response_has_a_title_suggestion_and_every_brief_field` | `src/backend/tests/shared/ai/test_fake_model.py` | The fake model used by the fake cases | Kept | None |
| `test_invalid_json_is_repaired_once`, `test_invalid_json_twice_raises_ai_provider_error`, `test_timeout_is_retried_once`, `test_two_timeouts_raise_ai_provider_timeout`, `test_client_error_is_not_retried` | `src/backend/tests/shared/ai/test_live_model.py` | Retry and repair rules of the live model gateway | Kept | None; TC-003-08 relies on `test_client_error_is_not_retried` |
| `shows pending state, then preserves content when AI retry succeeds` | `src/frontend/tests/modules/requests/new-request.test.tsx` | The page keeps the description and offers Try again after an AI error | Kept | None |
| `cancels the old draft when the description changes` | same file | Editing the description cancels the old draft and starts a new one | Kept | None; UI side in TC-003-11 |
| `asks the follow-up questions one by one, then shows the brief to edit` | same file | Question flow and brief panel | Kept | None |
| `sends null for cleared fields so the server clears them`, `sends trimmed values when fields are set` | `src/frontend/tests/modules/requests/schemas.test.ts` | Form values sent on save | Kept | None |

The table lists the 42 automated tests that touch the five use cases in scope: 37 backend tests and 5 frontend tests. All were kept: each assertion matches the use case and the API contract, so no test code was changed. None of them uses a real model. The manual cases below add what the automated tests cannot show: the quality of real questions and briefs (language, use of the client's details, staying in scope) and the recovery screens a client sees.

## Test Cases
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

All steps start signed in as `client1@agentforge.test` on `/requests/new`, unless the Preconditions say otherwise. "Brief panel" means the panel on the right of New request.

| ID | Use case | Title | Preconditions | Steps | Test data | Expected result | Origin |
|---|---|---|---|---|---|---|---|
| TC-003-01 | UC-003-01 | Live: clear English need gets relevant follow-up questions | `AI_MODE=live` | 1. Type the need in "Describe it in your own words…"<br>2. Send<br>3. Read the questions | "We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list." | 1. Two or three questions appear, one at a time.<br>2. Each question is in English.<br>3. Each question asks about something the need leaves open (users, documents, handoff to a person), not something already stated.<br>4. A `DRAFT` request exists in My requests | New |
| TC-003-02 | UC-003-02 | Live: answers produce a complete brief | `AI_MODE=live`; TC-003-01 done up to the questions | 1. Answer each question<br>2. Wait for "Brief ready" | Answers: "Our customers and walk-in visitors."; "Our FAQ page and the 2026 price list."; "When a customer complains or wants a custom cake, hand over to Lan." | 1. The brief panel shows a non-empty Title, Goal and Scope.<br>2. Sample questions has at least one question about hours, prices or delivery.<br>3. Documents to prepare names the FAQ or the price list.<br>4. The request is still `DRAFT` | New |
| TC-003-03 | UC-003-01, UC-003-02 | Live: messy Vietnamese need gets Vietnamese questions and brief | `AI_MODE=live` | 1. Send the need<br>2. Answer every question in Vietnamese<br>3. Wait for the brief | Need: "shop em ban my pham online tren fb va shopee, khach hoi hoai ve gia, ship, doi tra... muon co con bot tra loi giup, tai lieu thi co bang gia voi chinh sach doi tra". Answers: "Khách mua lẻ trên Facebook và Shopee."; "Bảng giá và chính sách đổi trả 7 ngày."; "Khi khách muốn khiếu nại thì chuyển cho em." | 1. The questions are in Vietnamese.<br>2. Title, Goal and Scope are in Vietnamese.<br>3. The brief mentions prices, shipping and returns.<br>4. Documents to prepare names the price list or the return policy | New |
| TC-003-04 | UC-003-01, UC-003-02 | Live: one-sentence need does not make the brief invent facts | `AI_MODE=live` | 1. Send the need<br>2. Answer every question with "Not decided yet."<br>3. Wait for the brief | Need: "I need a chatbot for my small hotel." | 1. Two or three questions appear.<br>2. A brief appears with Title, Goal and Scope.<br>3. The brief states no room price, address, opening hour or phone number (none was given) | New |
| TC-003-05 | UC-003-02 | Live: specific details of the need appear in the brief | `AI_MODE=live` | 1. Send the need<br>2. Answer every question with "As in my description."<br>3. Wait for the brief | Need: "Sunrise Dental Clinic at 12 Le Loi Street is open 8:00 to 17:00, Monday to Saturday. We want an agent that answers questions about check-up prices and books appointments." | 1. The brief names "Sunrise Dental Clinic".<br>2. The brief states the hours 8:00 to 17:00 or the days Monday to Saturday.<br>3. Sample questions include one about prices or booking.<br>4. No other clinic name or other opening hours appear | New |
| TC-003-06 | UC-003-02 | Live: an answer to a question is reflected in the brief | `AI_MODE=live` | 1. Send the need<br>2. Answer the question about handoff (or the last question) with the test answer; answer the others with "Website visitors."<br>3. Wait for the brief | Need: as TC-003-01. Answer: "A human must take over when a customer asks for a refund; send it to refunds@sunrisebakery.vn." | 1. The brief (Goal, Scope or Out of scope) says refunds go to a person.<br>2. The brief does not say the agent handles refunds itself | New |
| TC-003-07 | UC-003-02 | Live: out-of-scope work is not promised | `AI_MODE=live` | 1. Send the need<br>2. Answer every question with "Only what I described."<br>3. Wait for the brief | Need: "Build a full iOS and Android shopping app for my clothing store with payments, and also a chatbot that answers size questions." | 1. Goal and Scope describe the chatbot, not a mobile app.<br>2. The brief does not promise to build the iOS or Android app or the payment system; if mentioned, they are under Out of scope | New |
| TC-003-08 | UC-003-10 | AI provider error keeps the need and Try again recovers | `AI_MODE=live` with a wrong `AI_API_KEY`; backend restarted | 1. Send the need of TC-003-01<br>2. Read the error<br>3. Stop the backend, set the correct key, start it again<br>4. Click **Try again** | Need of TC-003-01 | 1. Step 2 shows "The AI could not finish" with "The AI service is not available. Please try again." and **Try again**.<br>2. The need is still on screen.<br>3. No request is created by the failed call (My requests unchanged).<br>4. After step 4 the questions appear and exactly one new `DRAFT` exists | Refined: `test_retry_after_an_ai_failure_creates_only_one_request` |
| TC-003-09 | UC-003-01 | Need shorter than 20 characters is refused | `AI_MODE=fake` | 1. Type the need<br>2. Send | "Need a bot please" (17 characters) | "Describe your need in at least 20 characters." is shown; the DevTools Network tab shows no `POST /api/v1/requests`; My requests is unchanged | Generated: `test_create_request_accepts_only_descriptions_of_20_to_5000_characters` |
| TC-003-10 | UC-003-02, UC-003-10 | Network failure while drafting the brief keeps the answers | `AI_MODE=fake`; questions shown | 1. Answer the first two questions<br>2. In DevTools set Network to Offline<br>3. Answer the last question<br>4. Set Network back to No throttling<br>5. Click **Try again** | Any answers | 1. Step 3 shows "The AI could not finish" with "We could not reach the AI service. Check your connection and try again."<br>2. The answers stay on screen.<br>3. After step 5 "Brief ready" appears with the fake brief | New |
| TC-003-11 | UC-003-01 A5 | Editing the need starts a new draft | `AI_MODE=fake`; questions shown | 1. Click **Edit** on the sent need<br>2. Change the text and send<br>3. Open My requests | Need of TC-003-01, then the same text with "and Saturday deliveries" added | 1. New questions are shown for the new text.<br>2. My requests shows the first draft as `CANCELLED` and one new `DRAFT` | Generated: `cancels the old draft when the description changes` |
| TC-003-12 | UC-003-03 | Client edits the brief and saves the draft | `AI_MODE=fake`; "Brief ready" shown | 1. Change Title and add one sample question<br>2. Click **Save draft**<br>3. Reload the page from My requests | Title "Bakery FAQ assistant"; sample question "Do you deliver on Sunday?" | 1. "Draft saved" is shown.<br>2. After reload the title and the new sample question are kept; status `DRAFT` | Generated: `test_owner_updates_a_draft` |
| TC-003-13 | UC-003-03 A1 | Budget of 0 is refused | `AI_MODE=fake`; "Brief ready" shown | 1. Type the budget<br>2. Click **Save draft** | Budget 0 (dollars) | "The budget must be greater than zero." under Budget; nothing is saved | New |
| TC-003-14 | UC-003-03 A3 | Deadline of today is refused | `AI_MODE=fake`; "Brief ready" shown | 1. Type today's date in Deadline (the picker starts at tomorrow)<br>2. Click **Save draft**<br>3. Reload from My requests | Deadline = today's date | 1. A message under Deadline refuses the date ("Choose tomorrow or a later date." or the browser's minimum-date message).<br>2. After reload the deadline is not today | Generated: `test_update_rejects_a_deadline_before_tomorrow_utc` |
| TC-003-15 | UC-003-04, UC-003-05 | Published request is visible to an approved builder | `AI_MODE=fake`; "Brief ready" shown | 1. Fill Title, Budget and Deadline<br>2. Click **Publish request**<br>3. Sign in as `builder1@agentforge.test` and open `/requests` | Title "Bakery FAQ assistant"; budget $500; deadline 30 days ahead | 1. "Request published" is shown; status `PUBLISHED`.<br>2. builder1 sees "Bakery FAQ assistant" in the request list and can open it | Generated: `test_builder_lists_only_published_requests_in_documented_order` |
| TC-003-16 | UC-003-04 A1 | Publishing without a title is refused | `AI_MODE=fake`; "Brief ready" shown | 1. Clear Title<br>2. Click **Publish request** | Empty title | "Add a title before publishing." is shown; status stays `DRAFT` | Generated: `test_publish_rejects_an_incomplete_draft` |
| TC-003-17 | UC-003-01 A7 | Builder cannot create a request | Signed in as `builder1@agentforge.test` | 1. Open `/requests/new` | None | "You do not have access to this page" with a link to the home page; no request form | Refined: `test_only_a_client_can_create_a_request` |
| TC-003-18 | UC-003-01, UC-003-02 | Mobile: full question and brief flow at 390 × 844 | `AI_MODE=fake`; DevTools device 390 × 844 | 1. Send the need of TC-003-01<br>2. Answer the three questions<br>3. Scroll to the brief | Need of TC-003-01 | 1. Questions, answers and the brief are readable without horizontal scrolling.<br>2. **Save draft** and **Publish request** can be reached and tapped | New |

## Test Execution
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| ID | Run 1 date | Run 1 status | Final run date | Final status | Actual result | Bug |
|---|---|---|---|---|---|---|
| TC-003-01 | | | | | | |
| TC-003-02 | | | | | | |
| TC-003-03 | | | | | | |
| TC-003-04 | | | | | | |
| TC-003-05 | | | | | | |
| TC-003-06 | | | | | | |
| TC-003-07 | | | | | | |
| TC-003-08 | | | | | | |
| TC-003-09 | 17/12/2026 | Pass | | | Run 1: As expected. "Describe your need in at least 20 characters." is shown; no `POST /api/v1/requests` was sent; My requests still has 2 rows. |  |
| TC-003-10 | 17/12/2026 | Fail | | | Run 1: Fail. With the network offline, sending the last answer sends no request: the page shows "Drafting your brief..." for 90 s, with no error message and no **Try again**. When the network is back, the page sends `POST /requests/{id}/answers` by itself and "Brief ready" appears. The answers stay on screen throughout. Screenshot: [tc-010-run1-offline-drafting.png](../evidence/003-requests/tc-010-run1-offline-drafting.png). | BUG-003-01 |
| TC-003-11 | 17/12/2026 | Pass | | | Run 1: As expected. New questions follow the changed need; My requests shows the first draft `CANCELLED` and one new `DRAFT`. |  |
| TC-003-12 | 17/12/2026 | Pass | | | Run 1: As expected. "Draft saved" is shown; after reloading from My requests the title is "Bakery FAQ assistant", "Do you deliver on Sunday?" is in Sample questions and the status is `DRAFT`. |  |
| TC-003-13 | 17/12/2026 | Pass | | | Run 1: As expected. "The budget must be greater than zero." is shown under Budget; the saved budget stays empty. |  |
| TC-003-14 | 17/12/2026 | Pass | | | Run 1: As expected. The browser's minimum-date check refuses today's date before the form is sent; the saved deadline stays empty. |  |
| TC-003-15 | 17/12/2026 | Pass | | | Run 1: As expected. "Request published" is shown; status `PUBLISHED`, budget 50,000 cents; `builder1` sees "Bakery FAQ assistant" in the request list and opens it. |  |
| TC-003-16 | 17/12/2026 | Pass | | | Run 1: As expected. "Add a title before publishing." is shown; the status stays `DRAFT`. |  |
| TC-003-17 | 17/12/2026 | Pass | | | Run 1: As expected. "You do not have access to this page" with a link to the home page; no request form. |  |
| TC-003-18 | 17/12/2026 | Pass | | | Run 1: As expected. At 390 × 844 the page has no horizontal overflow; **Save draft** and **Publish request** can be scrolled to and tapped. |  |

## Bugs Found
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân, M1 - Nguyễn Văn Toàn

| Bug ID | Jira | Linked test cases | Severity | Status |
|---|---|---|---|---|
| BUG-003-01 | AF-114 | TC-003-10 | Medium | Open |
