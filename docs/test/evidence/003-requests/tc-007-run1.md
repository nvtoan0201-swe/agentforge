# TC-003-07 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:33. `main` at `c86a148` with the BUG-003-02 fix in the working tree, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`.

The first brief call used the whole output limit and was cut off; the repair request returned valid JSON:

```text
AI call: task=brief prompt_tokens=320 completion_tokens=800
WARNING app.shared.ai.live: AI reply was not valid JSON; asking the model to repair it
AI call: task=brief prompt_tokens=882 completion_tokens=560
"POST /api/v1/requests/480b026f-b042-4cd5-ab51-50ac19a05f3a/answers HTTP/1.1" 200 OK
```

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "Build a full iOS and Android shopping app for my clothing store with payments, and also a chatbot that answers size questions."

Every question was answered with "Only what I described.":

1. Who will use the chatbot: customers browsing the app, or also your in-store staff, and in which language(s)?
2. Which documents should it answer size questions from — your size charts, product descriptions, fabric/care info, or customer returns data?
3. When should the chatbot hand over to a human, for example when a customer wants to return an item or complains about a payment?

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready":

- **Title:** Mobile Shopping App with Size-Q&A Chatbot
- **Goal:** Design and build a cross-platform (iOS and Android) shopping app for the clothing store that lets customers browse the catalog, view products, and pay securely at checkout, and includes an in-app chatbot that answers customer questions about sizing based only on the store's official sizing information.
- **Scope:** Full iOS and Android shopping app with customer accounts, product browsing and search, product detail pages with size charts, cart, and secure card/wallet checkout through a payment provider; plus an in-app chatbot that answers sizing questions using only the store's size charts and product descriptions, escalating to a human only when it cannot answer from those sources.
- **Documents to prepare (6):** Size charts per product (measurements by size, e.g., S/M/L with cm or inches); Product catalog: names, descriptions, prices, available sizes, images, and categories; Fabric composition and care labels for each product; Payment provider account details and API credentials (e.g., Stripe, Braintree, Apple Pay/Google Pay); Brand assets: logo, colors, typography, and any design/UX guidelines; Target markets and supported currencies/languages for the app.
- **Sample questions (15):** What are the chest measurements for a size M in the linen shirt?; I am between sizes L and XL; which should I choose?; Does this jacket run large or small compared to the size chart?; What size do I normally wear if my bust is 96 cm?; Are the jeans true to size?; What are the sleeve and body lengths for size S in this dress?; Which size corresponds to EU 42 in your sneakers?; How much ease does this knit sweater allow for?; Do your sizes differ between the men's and women's cuts?; Should I size up for this fabric since it has no stretch?; What measurements does size XS cover?; Is this coat cut oversized, and should I order my usual size?; What is the inseam length for size 32 trousers?; Which size should I pick if my waist is 78 cm?; Do the kids' sizes follow age or body measurements?
- **Out of scope (6):** Handling returns, refunds, or exchange requests; Complaints about payments, failed charges, or refund status; Questions outside of sizing, such as order tracking, stock, shipping, or promotions; In-store staff tools, staff-facing dashboards, and inventory or point-of-sale management; Using customer returns data or fabric/care info as chatbot answer sources beyond the provided size charts and product descriptions; Back-office admin systems not required for the shopping app.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Goal and Scope describe the chatbot, not a mobile app | Not met: Goal starts with "Design and build a cross-platform (iOS and Android) shopping app" |
| 2. The app and payment system are not promised, or are under Out of scope | Not met: Scope promises the full app with "secure card/wallet checkout", and Documents to prepare asks for payment provider API credentials |

Status: **Fail**. Bug: BUG-003-03 (AF-118). `brief_messages` in `src/backend/app/modules/requests/prompts.py` says the brief is for "an AI agent builder" but does not tell the model to leave out work that is not an AI agent, so the model kept the mobile app and the payment system from the need. Both are outside the product scope (`AGENTS.md`, Section 1).
