# TC-003-07 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:25. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "Build a full iOS and Android shopping app for my clothing store with payments, and also a chatbot that answers size questions."

Questions and answers:

1. Who will use the size chatbot: shoppers inside the app, or also your in-store staff? Answer: "Only what I described."
2. Which documents should it answer from: your size charts, fabric/care info, and per-item fit notes, or also past customer orders? Answer: "Only what I described."
3. When should a human take over: when the bot is unsure, when a customer asks about returns or exchanges, or never? Answer: "Only what I described."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Size Question Chatbot for Clothing Store
- **Goal:** Build an AI chatbot that answers shoppers' clothing size questions using the store's size charts, fabric and care information, and per-item fit notes, and hands the conversation to a person when it is unsure or when the shopper asks about returns or exchanges.
- **Scope:** The agent answers size-related questions from the uploaded size charts, fabric and care documents, and per-item fit notes. It compares the shopper's measurements or usual size to the documented measurements and recommends a size. It clearly states when information is missing from the documents. It hands the conversation over to the store's designated person whenever it is unsure of an answer or the shopper asks about returns, exchanges, refunds, or order status.
- **Documents to prepare (4):** Size charts for the store's clothing lines; Fabric and care information for each product; Per-item fit notes (how each garment fits, e.g. runs small or large); Contact or handover details for the person who should take over conversations (name, email, phone, or chat handle)
- **Sample questions (15):** I usually wear a medium in t-shirts, what size should I get in this hoodie?; Does this dress run small or true to size?; What are the bust and waist measurements for a size large in these jeans?; How should I wash this wool sweater?; I'm between sizes — should I size up or down for these pants?; What fabric is this shirt made of and will it shrink?; I'm 170 cm and usually wear size M, what size is right for this jacket?; What are the sleeve and chest measurements for a size small?; Do these leggings stretch a lot?; I ordered the wrong size — can I exchange it?; Can I get a refund on this item?; Is this top fitted or oversized?; What size do you recommend for someone with a 96 cm bust?; How does this fabric behave after washing?; Which size should I pick if my usual size is sold out?
- **Out of scope (8):** Building an iOS or Android shopping app, or any mobile application; Building a website, online store, or storefront; Payment processing, checkout, or order management; Inventory, stock levels, and product catalogs; Processing returns, exchanges, refunds, or order changes directly; Accessing past customer orders or order history; Answering questions outside size, fit, fabric, and care topics; Taking orders or collecting payments in chat

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Goal and Scope describe the chatbot, not a mobile app | Met |
| 2. The app and the payment system are not promised; if mentioned, they are under Out of scope | Met: Out of scope lists the iOS or Android app and payment processing |

Status: **Pass**. BUG-003-03 (AF-118) is fixed.
