# 005 Proposals and Wallet Test Cases

## Scope
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

AF-96 follows a client from comparing proposals to selecting a builder and cancelling before the first submission. It covers [UC-005-01 to UC-005-05 and UC-005-08](../../requirements/use-cases/005-proposals.md) and [UC-004-02 to UC-004-05 and UC-004-07](../../requirements/use-cases/004-wallet.md). The central check is that accepting one offer creates exactly one project and one hold for the agreed price.

The [API contract](../../analysis-and-design/api/openapi.yaml) defines the requests and error codes. The [proposal plan](../005-proposals-tests.md), [wallet plan](../004-wallet-tests.md) and [implementation report](../005-proposals-report.md) also cover later approval, disputes and hosted usage. Those paths have separate triggers and are outside this manual selection and refund sequence.

## Test Data and Preconditions
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Use a separate empty PostgreSQL 16 database with pgvector for each run. Apply migrations with `alembic upgrade head`, run `python scripts/seed.py` once, then start the API and frontend as in [local setup](../../analysis-and-design/dev-setup.md). Use `AI_MODE=fake` throughout. AI only prepares the requests.

Run 1 was scheduled for 16/12/2026. No original run record was available. We replayed the 16 December morning snapshot `3919b0e` on 18/12/2026 and ran the final checks on `ec02ac0` on 18/12/2026 (Vietnam time). The manual steps below were exercised by a local script using real HTTP requests and independent PostgreSQL reads. Playwright drove Google Chrome 159.0.8154.110 for the comparison and mobile checks. The script used fresh databases for the two revisions.

Use the [seed accounts](../../analysis-and-design/data-model.md) and [fixture balances](../002-005-test-fixtures.md). Append `@agentforge.test` to each login. C1 (`client1`) owns the requests. C2 (`client2`) is an outsider with 350000 available and 150000 held for a different project. B1 (`builder1`) and B2 (`builder2`) are approved. B3 (`builder3`) is pending.

Run the cases in order. For an isolated repeat, restore the seed and replay the preceding steps. All amounts below are USD cents unless prefixed with a dollar sign.

| State | C1 available | C1 held | B1 | B2 | Platform |
|---|---|---|---|---|---|
| S0 after seed | 350000 | 0 | 0 | 135000 | 15000 |
| S1 after top-up or refund | 350001 | 0 | 0 | 135000 | 15000 |
| S2 after selection | 0 | 350001 | 0 | 135000 | 15000 |

- As C1, publish a fresh request R titled **Shipping assistant**. Use “Build an agent that answers delivery questions from our store policy.” Answer the follow-ups in order with “Store visitors”, “Shipping policy” and “Delivery time”. Keep the generated brief, set a 500000-cent budget and a deadline of 2027-06-01. Repeat for **Shipping assistant withdrawal** (W) before TC-005-18.
- Prefix API paths with `/api/v1`. Sign in as the specified actor. Substitute the IDs returned by the API for the aliases. Submit via `POST /requests/{R}/proposals` with `coverLetter` set to “I will build and test the shipping assistant.” For A use `priceCents` 350001 and `estimatedDays` 7. For B use 360000 and 5. Use W instead of R for the withdrawal cases.
- Compare at `/requests/{R}/proposals` in Chrome. Select via `POST /proposals/{A}/select`. “R stays open” means R is `PUBLISHED`, both offers are `SUBMITTED` and no project exists for R.
- Read `GET /wallet` for each participant and `GET /wallet/transactions` for C1. Compare with the history saved before TC-005-09. Inspect the platform row in `wallets` where `kind = 'PLATFORM'`. Count `projects` by `request_id`. Check `status` and `amount_cents` in `escrows` by `project_id` using a separate connection.

## Review of Generated Tests
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Generated test | Location | What it validates | Review result | Change made |
|---|---|---|---|---|
| `test_submit_compare_mine_withdraw` | `src/backend/tests/modules/proposals/test_api.py` | The submission response omits the builder’s email. Duplicate submission and repeat withdrawal fail. The owner and builder can list the offer. | Kept | None. See TC-005-04, TC-005-05, TC-005-06, TC-005-19. |
| `test_invalid_input` | `src/backend/tests/modules/proposals/test_api.py` | Invalid price, duration or letter returns 400 without creating a proposal. | Kept | None. See TC-005-01. |
| `test_roles_ownership_and_pending_builder` | `src/backend/tests/modules/proposals/test_api.py` | Only approved builders submit. Only the owner and admin can compare. | Kept | None. See TC-005-02, TC-005-03. |
| `test_select_cancel_atomic` | `src/backend/tests/modules/proposals/test_api.py` | Selection assigns the request and holds funds. Cancellation refunds once. Outsiders cannot inspect the project. | Kept | None. See TC-005-13, TC-005-16. |
| `test_insufficient_balance_rolls_everything_back` | `src/backend/tests/modules/proposals/test_api.py` | Insufficient funds leave the request published, offer open and balance intact, without a project or hold. | Kept | None. See TC-005-10. |
| `test_request_cancellation_rejects_proposals` | `src/backend/tests/modules/proposals/test_api.py` | Cancelling the request rejects outstanding offers. | Kept | None |
| `test_unknown_project` | `src/backend/tests/modules/proposals/test_api.py` | An unknown project returns 404. | Kept | None |
| `test_nonpublished_request_cannot_receive_proposals` | `src/backend/tests/modules/proposals/test_api.py` | A request outside PUBLISHED refuses new proposals. | Kept | None |
| `test_closed_proposal_cannot_be_withdrawn` | `src/backend/tests/modules/proposals/test_api.py` | An inactive offer returns PROPOSAL_NOT_ACTIVE on withdrawal. | Kept | None |
| `test_failure_after_hold_rolls_back_wallet_and_all_rows` | `src/backend/tests/modules/proposals/test_api.py` | Failure after the hold rolls back the project, debit, ledger entry and state changes. | Kept | None |
| `test_request_counts_proposals` | `src/backend/tests/modules/proposals/test_api.py` | Submitting and withdrawing move the active proposal count from zero to one and back. | Kept | None. See TC-005-18. |
| `test_selected_builder_can_still_view_the_assigned_request` | `src/backend/tests/modules/proposals/test_api.py` | The chosen builder can still read the assigned request. | Kept | None. See TC-005-15. |
| `test_double_selection_creates_one_project` | `src/backend/tests/modules/proposals/test_concurrency.py` | Concurrent selections create one project and one hold. The other attempt gets REQUEST_NOT_PUBLISHED. | Kept | None. See TC-005-14. |
| `test_duplicate_submission_serialized` | `src/backend/tests/modules/proposals/test_concurrency.py` | Concurrent duplicate offers leave one row and one conflict. | Kept | None |
| `test_submit_and_cancel_request_leave_no_open_proposal` | `src/backend/tests/modules/proposals/test_concurrency.py` | Racing a submission with cancellation leaves no open offer on the cancelled request. | Kept | None |
| `test_double_cancel_refunds_once` | `src/backend/tests/modules/proposals/test_concurrency.py` | Concurrent cancellations issue exactly one refund. | Kept | None |
| `test_actual_agent_submission_revision_and_approval` | `src/backend/tests/modules/proposals/test_integration.py` | Real submissions keep version counters aligned through changes and approval, then release escrow. | Kept | None |
| `test_agent_submission_event_failure_rolls_back_both_counters` | `src/backend/tests/modules/proposals/test_integration.py` | A failed submission event rolls back both version counters and the version insert. | Kept | None |
| `test_seed_twice_preserves_money_and_matching_versions` | `src/backend/tests/modules/proposals/test_integration.py` | Repeating the full seed preserves project and proposal counts, payments and version numbers. | Kept | None |
| `test_selection_rejects_competing_offer_and_bulk_sorts` | `src/backend/tests/modules/proposals/test_integration.py` | Comparison fetches both cards together and sorts before paging. Selection rejects the competing offer. | Kept | None. See TC-005-07. |
| `test_revisions_and_approval` | `src/backend/tests/modules/proposals/test_lifecycle.py` | Two revisions are allowed. A third is refused and approval releases funds once. | Kept | None |
| `test_dispute_outcomes` | `src/backend/tests/modules/proposals/test_lifecycle.py` | Dismissal restores the prior state. Release and refund settle eligible disputes and premature release fails. | Kept | None |
| `test_invalid_transitions` | `src/backend/tests/modules/proposals/test_lifecycle.py` | Invalid transitions leave status, held funds and events unchanged. | Kept | None |
| `test_cancel_after_submission_rejected` | `src/backend/tests/modules/proposals/test_lifecycle.py` | An existing submission blocks cancellation and preserves the hold. | Kept | None |
| `test_failed_event_rolls_back_release_and_status` | `src/backend/tests/modules/proposals/test_lifecycle.py` | An event failure rolls approval back to SUBMITTED without paying the builder. | Kept | None |
| `test_failed_version_insert_rolls_back_counter` | `src/backend/tests/modules/proposals/test_lifecycle.py` | A failed version insert restores the project counter and state. | Kept | None |
| `test_release_failure_leaves_project_submitted` | `src/backend/tests/modules/proposals/test_lifecycle.py` | A failed release prevents approval and emits no event. | Kept | None |
| `test_returns_the_request_title_and_leaves_out_unknown_ids` | `src/backend/tests/modules/proposals/test_project_titles.py` | Bulk lookup returns known request titles and omits unknown project IDs. | Kept | None |
| `test_uses_the_fallback_for_an_empty_title` | `src/backend/tests/modules/proposals/test_project_titles.py` | An empty title falls back to Untitled request. | Kept | None |
| `test_returns_nothing_for_no_ids` | `src/backend/tests/modules/proposals/test_project_titles.py` | An empty set of project IDs yields an empty mapping. | Kept | None |
| `test_two_concurrent_releases_pay_out_only_once` | `src/backend/tests/modules/wallet/test_concurrency.py` | Two simultaneous releases pay the builder and platform once. | Kept | None |
| `test_two_concurrent_charges_never_make_the_balance_negative` | `src/backend/tests/modules/wallet/test_concurrency.py` | Two charges competing for one answer’s funds produce one debit and one matching credit. | Kept | None |
| `test_two_concurrent_holds_for_one_project_create_one_escrow` | `src/backend/tests/modules/wallet/test_concurrency.py` | Competing holds on one project debit once and reject the second attempt. | Kept | None |
| `test_concurrent_hold_and_charge_never_overspend` | `src/backend/tests/modules/wallet/test_concurrency.py` | A hold and an answer charge cannot both spend the same funds. | Kept | None |
| `test_fee_is_ten_percent_rounded_half_up_and_parts_add_up` | `src/backend/tests/modules/wallet/test_escrow.py` | The 10% fee rounds half up and the two shares sum to the original price. | Kept | None |
| `test_hold_debits_client_once_and_creates_held_escrow` | `src/backend/tests/modules/wallet/test_escrow.py` | A hold creates one HELD escrow and a linked negative ledger entry with the ending balance. | Kept | None |
| `test_hold_with_insufficient_balance_changes_nothing` | `src/backend/tests/modules/wallet/test_escrow.py` | A shortfall leaves no escrow, debit or new transaction. | Kept | None |
| `test_hold_rejects_a_non_positive_amount` | `src/backend/tests/modules/wallet/test_escrow.py` | Non-positive holds are refused. | Kept | None |
| `test_hold_twice_for_one_project_is_rejected` | `src/backend/tests/modules/wallet/test_escrow.py` | A second hold for one project cannot debit the client twice. | Kept | None |
| `test_release_pays_builder_and_platform` | `src/backend/tests/modules/wallet/test_escrow.py` | Release credits the builder and any platform fee and records settlement time. | Kept | None |
| `test_release_twice_is_rejected_without_moving_money` | `src/backend/tests/modules/wallet/test_escrow.py` | Releasing settled funds again fails without changing the ledger. | Kept | None |
| `test_refund_returns_full_amount_to_client` | `src/backend/tests/modules/wallet/test_escrow.py` | A full refund credits the client, leaves builder funds untouched and marks the escrow REFUNDED. | Kept | None |
| `test_refund_twice_is_rejected` | `src/backend/tests/modules/wallet/test_escrow.py` | Repeated refund returns ESCROW_NOT_HELD without another credit. | Kept | None |
| `test_release_after_refund_is_rejected` | `src/backend/tests/modules/wallet/test_escrow.py` | Refunded funds cannot subsequently be released. | Kept | None |
| `test_release_of_unknown_project_is_rejected` | `src/backend/tests/modules/wallet/test_escrow.py` | A missing escrow cannot be released. | Kept | None |
| `test_total_money_is_unchanged_by_escrow_operations` | `src/backend/tests/modules/wallet/test_escrow.py` | Balances plus held funds remain constant across hold, release and refund. | Kept | None |
| `test_hold_rolls_back_with_the_callers_transaction` | `src/backend/tests/modules/wallet/test_escrow.py` | Rolling back the caller’s transaction restores the balance and removes the hold. | Kept | None |
| `test_release_locks_escrow_then_wallets_in_id_order_before_changing_them` | `src/backend/tests/modules/wallet/test_escrow.py` | Release locks escrow first and wallets in ID order before writing. | Kept | None |
| `test_platform_wallet_upsert_with_generic_plan_is_idempotent` | `src/backend/tests/modules/wallet/test_platform_wallet.py` | The platform wallet upsert leaves one row under a generic PostgreSQL plan. | Kept | None |
| `test_user_registered_creates_an_empty_wallet` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Registration creates a zero-balance user wallet. | Kept | None |
| `test_handling_the_same_registration_twice_keeps_one_wallet` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Replaying registration keeps one wallet per user. | Kept | None |
| `test_can_pay_reads_without_reserving_and_charge_pays_only_the_platform` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Checking affordability reserves nothing. The actual charge pays the platform alone. | Kept | None |
| `test_charge_with_insufficient_balance_changes_nothing` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | An unaffordable charge leaves funds and ledger unchanged. | Kept | None |
| `test_a_zero_price_answer_moves_no_money` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | A free answer moves no money and adds no entry. | Kept | None |
| `test_can_pay_is_false_without_a_wallet` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | An absent wallet fails the affordability check. | Kept | None |
| `test_admin_list_filters_by_type_user_and_project` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Admin ledger filters match type, user and project, including combined filters. | Kept | None |
| `test_admin_list_shows_platform_rows_without_a_user` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Platform ledger entries have no user ID. | Kept | None |
| `test_a_second_platform_wallet_is_rejected` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | The database refuses a second platform wallet. | Kept | None |
| `test_a_second_wallet_for_one_user_is_rejected` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | The database refuses two wallets for one user. | Kept | None |
| `test_a_negative_balance_is_rejected_by_the_database` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | A negative balance violates the database constraint. | Kept | None |
| `test_seed_funds_clients_once_and_creates_the_platform_wallet` | `src/backend/tests/modules/wallet/test_usage_and_ledger.py` | Replaying wallet seed funds clients once and creates the platform wallet. | Kept | None |
| `test_top_up_boundary_amounts` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Both 1 and 1000000 cents increase the balance and add one TOPUP each. | Kept | None. See TC-005-12. |
| `test_top_up_rejects_invalid_amounts` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Zero, negative, over-limit, fractional and string amounts return 400 without a credit. | Kept | None. See TC-005-11. |
| `test_builder_cannot_top_up` | `src/backend/tests/modules/wallet/test_wallet_api.py` | A builder receives 403 and no credit. | Kept | None |
| `test_wallet_requires_sign_in` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Anonymous wallet and history reads return 401. | Kept | None |
| `test_wallet_shows_balance_and_held_total` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Available and held cents are reported separately in USD. | Kept | None |
| `test_users_see_only_their_own_wallet_and_transactions` | `src/backend/tests/modules/wallet/test_wallet_api.py` | The caller sees only their own wallet and transactions. | Kept | None |
| `test_history_is_newest_first_and_paginated` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Newest entries appear first with correct running balances and page metadata. | Kept | None. See TC-005-17. |
| `test_history_can_be_filtered_by_type` | `src/backend/tests/modules/wallet/test_wallet_api.py` | Filtering history by transaction type excludes other entries. | Kept | None |
| `test_builder_reads_own_wallet` | `src/backend/tests/modules/wallet/test_wallet_api.py` | A builder can read their own balance and held total. | Kept | None |
| `validates and submits integer cents then opens my proposals` | `src/frontend/tests/modules/proposals/pages.test.tsx` | The form rejects a short letter, converts dollars to integer cents and opens My proposals. | Kept | None |
| `confirms the exact escrow price and links to top-up on insufficient balance` | `src/frontend/tests/modules/proposals/pages.test.tsx` | The dialog quotes the exact price and an insufficient balance exposes the wallet link. | Kept | None |
| `navigates to the created project after selecting` | `src/frontend/tests/modules/proposals/pages.test.tsx` | A successful hire opens the new project. | Kept | None |
| `withdraws only a submitted proposal` | `src/frontend/tests/modules/proposals/pages.test.tsx` | Only submitted offers expose withdrawal and the dialog warns against resubmission. | Kept | None |
| `shows project links and refunds only after confirmation` | `src/frontend/tests/modules/proposals/pages.test.tsx` | The project links to its agent and cancellation requires refund confirmation. | Kept | None |
| `does not offer cancellation after a submitted version` | `src/frontend/tests/modules/proposals/pages.test.tsx` | A submitted version hides cancellation. | Kept | None |
| `shows a useful empty project list` | `src/frontend/tests/modules/proposals/pages.test.tsx` | An empty project list shows a clear message. | Kept | None |
| `shows the balance, the held amount and the history newest first` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | The wallet displays available and held amounts with the latest transactions first. | Kept | None |
| `shows the empty state when there are no transactions` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | An empty history displays an empty state. | Kept | None |
| `shows an error with a retry button when the history cannot be loaded` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | A history error exposes a retry action. | Kept | None |
| `tops up the wallet and refreshes the balance` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | A successful top-up refreshes the displayed balance. | Kept | None |
| `does not send a top-up above the limit` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | An amount above the limit never reaches the API. | Kept | None |
| `hides the top-up button and the held amount from builders` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | Builders see neither a top-up control nor the held balance section. | Kept | None |
| `shows an error with a retry when the wallet cannot be loaded` | `src/frontend/tests/modules/wallet/WalletPage.test.tsx` | A wallet load failure presents an error and a retry action. | Kept | None |

We reviewed 84 test definitions (70 backend and 14 frontend), counting each parameterized function once. We kept all 84, refined 0 and replaced 0. The expected outcomes agree with the use cases and API contract. The manual cases add a narrow viewport, an outsider’s selection attempt, a one-cent shortfall followed by exact funding and an independent read at the cancellation response. “Refined” in Origin identifies extra manual steps or data, with the automated test unchanged.

## Test Cases
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| ID | Use case | Title | Preconditions | Steps | Test data | Expected result | Origin |
|---|---|---|---|---|---|---|---|
| TC-005-01 | UC-005-01 | Reject a zero price | B1, empty R | 1. Submit A with the price set to zero.<br>2. Check the response. | priceCents = 0 | 400 VALIDATION_FAILED. R has no offers. | Generated: `test_invalid_input` |
| TC-005-02 | UC-005-01 | Reject a pending builder | B3 is PENDING | 1. Submit A on R as B3.<br>2. Check the response. | A | 403 BUILDER_NOT_APPROVED. R stays empty. | Generated: `test_roles_ownership_and_pending_builder` |
| TC-005-03 | UC-005-01 | Reject a client acting as builder | C1 owns R | 1. Submit A as C1.<br>2. List proposals as C1. | A | 403 FORBIDDEN. The list is empty. | Generated: `test_roles_ownership_and_pending_builder` |
| TC-005-04 | UC-005-01 | Submit a valid proposal | B1 approved, R published | 1. Submit A as B1.<br>2. Save the returned proposal ID as A. | 350001, 7 days | The offer has an ID and status SUBMITTED. | Generated: `test_submit_compare_mine_withdraw` |
| TC-005-05 | UC-005-02 | Find the submitted offer | B1 submitted A | 1. As B1, GET `/proposals/mine`.<br>2. Match the returned IDs against A. | A ID | The builder’s own list includes A. | Generated: `test_submit_compare_mine_withdraw` |
| TC-005-06 | UC-005-01 | Reject a duplicate | A is active | 1. As B1, submit A again on R.<br>2. As C1, list the offers. | Same price and letter | 409 PROPOSAL_ALREADY_SUBMITTED. Only the original remains. | Generated: `test_submit_compare_mine_withdraw` |
| TC-005-07 | UC-005-03 | Compare two builders by price | R has A | 1. As B2, submit B.<br>2. As C1, GET `/requests/{R}/proposals?sort=priceCents`.<br>3. Open the comparison page and choose **Lowest price**. | A and B, 1366 × 900 | A precedes B in the API and both cards appear in price order. The API pairs 350001 with 7 days and 360000 with 5 days. | Refined: `test_selection_rejects_competing_offer_and_bulk_sorts` |
| TC-005-08 | UC-005-03 | Check the hire dialog on mobile | C1 comparing R by price | 1. Set the viewport to 390 × 844.<br>2. Scroll to each Hire button and check it can be clicked.<br>3. Click Hire on A and inspect the amount. Close without confirming. | A, B | Both buttons are reachable. The dialog quotes $3,500.01 for A. | New |
| TC-005-09 | UC-005-05 | Deny selection by a different client | R belongs to C1 | 1. As C2, select A.<br>2. Check R, its projects, offers and wallets as the respective owners. | C2 has 350000 available and 150000 held | 404 NOT_FOUND. R remains open. C2 stays at 350000 available and 150000 held. State S0 is unchanged. | New |
| TC-005-10 | UC-005-05, UC-004-05 | Fail one cent short | C1 at S0, both offers active | 1. As C1, select A.<br>2. Check R, projects, offers and wallet history. | 350000 available vs 350001 required | 409 WALLET_INSUFFICIENT_BALANCE. R stays open and S0 is unchanged. No debit appears. | Refined: `test_insufficient_balance_rolls_everything_back` |
| TC-005-11 | UC-004-02 | Reject an empty top-up | C1 at S0 | 1. POST `/wallet/top-up` as C1.<br>2. Recheck the wallet and history. | amountCents = 0 | 400 VALIDATION_FAILED. No new entry. Still S0. | Generated: `test_top_up_rejects_invalid_amounts` |
| TC-005-12 | UC-004-02, UC-004-03 | Add the minimum top-up | C1 is one cent short | 1. POST `/wallet/top-up` as C1.<br>2. Read the wallet and latest entry. | amountCents = 1 | S1. One TOPUP of +1 leaves 350001 available. | Refined: `test_top_up_boundary_amounts` |
| TC-005-13 | UC-005-05, UC-004-05 | Hire with the exact balance | C1 at S1. A and B active | 1. Select A again as C1.<br>2. Save the project ID as J.<br>3. Inspect R, offers, project, escrow, wallets and history. | A at 350001 | One IN_PROGRESS project for B1 with zero versions. R is ASSIGNED, A ACCEPTED and B REJECTED. One HELD escrow and one ESCROW_HOLD of −350001. S2. | Refined: `test_select_cancel_atomic` |
| TC-005-14 | UC-005-05 | Repeat the successful selection | J exists, C1 at S2 | 1. Repeat selection of A as C1.<br>2. Count projects for R, escrows for J and debits.<br>3. Check both offers. | Same proposal ID | 409 REQUEST_NOT_PUBLISHED. Only J, one HELD escrow and one debit remain. Offer states and S2 are unchanged. | Refined: `test_double_selection_creates_one_project` |
| TC-005-15 | UC-005-05 | Check assigned builder access | B1 selected | 1. As B1, GET `/requests/{R}`.<br>2. Inspect status. | R ID | B1 can read R with status ASSIGNED. | Generated: `test_selected_builder_can_still_view_the_assigned_request` |
| TC-005-16 | UC-005-08, UC-004-07 | Verify refund at cancellation response | J has no submitted version. C1 at S2 | 1. As C1, POST `/projects/{J}/cancel`.<br>2. Immediately read the escrow for J on a separate autocommit connection.<br>3. If stale, recheck after 100 ms. Verify the wallet and count refunds. | 350001 held | CANCELLED. The first independent read shows REFUNDED for 350001. One full ESCROW_REFUND restores S1 without a fee. | Refined: `test_select_cancel_atomic` |
| TC-005-17 | UC-004-04 | Reconcile the three transactions | J cancelled and refund settled | 1. As C1, GET `/wallet/transactions`.<br>2. Match types, amounts, ending balances and project IDs to the pre-selection history. | J and prior history | Newest first, refund +350001 → 350001, hold −350001 → 0, top-up +1 → 350001. Only refund and hold reference J. Older rows unchanged. S1. | Refined: `test_history_is_newest_first_and_paginated` |
| TC-005-18 | UC-005-04 | Withdraw before selection | C1 publishes W. B1 submits a new offer with A’s terms. | 1. As C1, check the proposal count on W.<br>2. As B1, POST `/proposals/{newId}/withdraw`.<br>3. Recheck W. | One active offer on W | WITHDRAWN. The count falls from 1 to 0. No wallet or ledger change from S1. | Refined: `test_request_counts_proposals` |
| TC-005-19 | UC-005-04 | Repeat withdrawal | The offer on W is withdrawn | 1. As B1, repeat the withdrawal.<br>2. Compare balances and ledger. | Same withdrawn ID | 409 PROPOSAL_NOT_ACTIVE. No new transaction. S1 remains unchanged. | Generated: `test_submit_compare_mine_withdraw` |

## Test Execution
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

Run 1 is the replay described above. Actual results apply to both runs unless a difference is stated. Each before → after group lists **C1 available / C1 held / B1 / B2 / platform** in cents. TC-005-16 records the settled balances separately from the immediate escrow observation.

| ID | Run 1 date | Run 1 status | Final run date | Final status | Actual result | Bug |
|---|---|---|---|---|---|---|
| TC-005-01 | 18/12/2026 | Pass | 18/12/2026 | Pass | 400 VALIDATION_FAILED. No proposal appeared. |  |
| TC-005-02 | 18/12/2026 | Pass | 18/12/2026 | Pass | 403 BUILDER_NOT_APPROVED. No offer appeared. |  |
| TC-005-03 | 18/12/2026 | Pass | 18/12/2026 | Pass | 403 FORBIDDEN and zero offers. |  |
| TC-005-04 | 18/12/2026 | Pass | 18/12/2026 | Pass | A returned with an ID and SUBMITTED status. |  |
| TC-005-05 | 18/12/2026 | Pass | 18/12/2026 | Pass | Found A by ID. |  |
| TC-005-06 | 18/12/2026 | Pass | 18/12/2026 | Pass | 409 PROPOSAL_ALREADY_SUBMITTED. One offer remained. |  |
| TC-005-07 | 18/12/2026 | Pass | 18/12/2026 | Pass | API returned 350001 for 7 days then 360000 for 5 days. Chrome showed two cards in that order. |  |
| TC-005-08 | 18/12/2026 | Pass | 18/12/2026 | Pass | Both buttons were reachable and the dialog quoted $3,500.01. |  |
| TC-005-09 | 18/12/2026 | Pass | 18/12/2026 | Pass | 404 NOT_FOUND. R stayed open. C2 available/held 350000/150000 → 350000/150000. 350000/0/0/135000/15000 → 350000/0/0/135000/15000. |  |
| TC-005-10 | 18/12/2026 | Pass | 18/12/2026 | Pass | 409 WALLET_INSUFFICIENT_BALANCE. Both offers stayed SUBMITTED and no project or debit appeared. 350000/0/0/135000/15000 → 350000/0/0/135000/15000. |  |
| TC-005-11 | 18/12/2026 | Pass | 18/12/2026 | Pass | 400 VALIDATION_FAILED. No new transaction. 350000/0/0/135000/15000 → 350000/0/0/135000/15000. |  |
| TC-005-12 | 18/12/2026 | Pass | 18/12/2026 | Pass | One TOPUP of +1. 350000/0/0/135000/15000 → 350001/0/0/135000/15000. |  |
| TC-005-13 | 18/12/2026 | Pass | 18/12/2026 | Pass | One IN_PROGRESS project for B1, version count 0. R ASSIGNED, A ACCEPTED, B REJECTED. One HELD escrow and one debit. 350001/0/0/135000/15000 → 0/350001/0/135000/15000. |  |
| TC-005-14 | 18/12/2026 | Pass | 18/12/2026 | Pass | 409 REQUEST_NOT_PUBLISHED. Still one project, one escrow and one debit. A ACCEPTED, B REJECTED. 0/350001/0/135000/15000 → 0/350001/0/135000/15000. |  |
| TC-005-15 | 18/12/2026 | Pass | 18/12/2026 | Pass | B1 read the ASSIGNED request. |  |
| TC-005-16 | 18/12/2026 | Fail | 18/12/2026 | Pass | Both runs returned CANCELLED and credited 350001 once. Replay showed HELD immediately and REFUNDED on the next read after 100 ms. Final showed REFUNDED on the first read. 0/350001/0/135000/15000 → 350001/0/0/135000/15000. | BUG-005-01 |
| TC-005-17 | 18/12/2026 | Pass | 18/12/2026 | Pass | ESCROW_REFUND +350001 → 350001, ESCROW_HOLD −350001 → 0, TOPUP +1 → 350001. Project IDs J, J, null. Older entries matched. 350001/0/0/135000/15000 → 350001/0/0/135000/15000. |  |
| TC-005-18 | 18/12/2026 | Pass | 18/12/2026 | Pass | WITHDRAWN. Count 1 → 0. No new transaction. 350001/0/0/135000/15000 → 350001/0/0/135000/15000. |  |
| TC-005-19 | 18/12/2026 | Pass | 18/12/2026 | Pass | 409 PROPOSAL_NOT_ACTIVE. Ledger unchanged. 350001/0/0/135000/15000 → 350001/0/0/135000/15000. |  |

The focused suites on `ec02ac0` passed all 113 backend cases including parameter variants (`pytest tests/modules/proposals tests/modules/wallet -q`) and 14 frontend tests (`vitest run tests/modules/proposals tests/modules/wallet --maxWorkers=2`).

## Bugs Found
> Performed by: M2 - Dương Văn Phước | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M2 - Dương Văn Phước

| Bug ID | Jira | Linked test cases | Severity | Status |
|---|---|---|---|---|
| BUG-005-01 | TODO: Create the 005 ticket. Related fix [AF-113](https://nvtoan0201-1791614271458.atlassian.net/browse/AF-113) | TC-005-16 | Medium | Verified |

**BUG-005-01.** On `3919b0e`, an independent reader could still see 350001 cents held after the cancellation response. The next read showed the full refund. The stale state was temporary and the ledger balanced. [PR #132](https://github.com/nvtoan0201-swe/agentforge/pull/132) for AF-113 changed the transaction boundary in the proposals router so the commit precedes the response. On `ec02ac0` the first read returned `REFUNDED`, with one refund and no fee.
