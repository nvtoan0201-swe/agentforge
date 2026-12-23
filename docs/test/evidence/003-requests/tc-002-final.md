# TC-003-02 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:24. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script. Continues TC-003-01.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list."

Questions and answers:

1. Who will update and review the assistant's answers: you, a staff member, or a developer? Answer: "Our customers and walk-in visitors."
2. Besides the FAQ and price list, should the assistant also answer from other sources such as cake order forms or delivery policies? Answer: "Our FAQ page and the 2026 price list."
3. When should the assistant hand over to a human, for example for custom cake orders, complaints, or payment issues? Answer: "When a customer complains or wants a custom cake, hand over to Lan."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Bakery FAQ and Price List Assistant
- **Goal:** Give customers and walk-in visitors of the District 1 bakery an assistant on the website that answers questions about opening hours, cake prices, and delivery using the bakery's FAQ page and 2026 price list, and hands over to Lan when a customer complains or wants a custom cake.
- **Scope:** Configure a question-answering assistant for the bakery website that: answers questions about opening hours, cake prices, and delivery strictly from the FAQ page and the 2026 price list; handles questions from customers and walk-in visitors; hands the conversation over to Lan when a customer makes a complaint or requests a custom cake; and tells the user when it does not have an answer in the provided documents.
- **Documents to prepare (2):** The bakery's FAQ page (opening hours, delivery, and other frequently asked questions); The 2026 cake price list
- **Sample questions (13):** What are your opening hours?; How much does a chocolate cake cost?; How much does a birthday cake cost?; Do you offer delivery?; How much is the delivery fee?; How far do you deliver?; Where is the bakery located in District 1?; How do I order a cake?; Do you have any cakes on sale this week?; What sizes of cakes are available?; How much does a custom cake cost?; Can I get a refund if my order is wrong?; I have a complaint about my order.
- **Out of scope (7):** Custom cake order taking, order capture, or order confirmations; Handling complaints, refunds, or payment issues directly (must hand over to Lan instead); Cake ordering forms, payment processing, or checkout functionality; Delivery tracking, scheduling, or dispatch systems; Editing or managing the FAQ page or price list content; Building or modifying the website itself, mobile apps, or other software integrations; Chatting about topics outside the FAQ page and 2026 price list

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Non-empty Title, Goal and Scope | Met |
| 2. A sample question about hours, prices or delivery | Met |
| 3. Documents to prepare names the FAQ or the price list | Met: both |
| 4. The request is still `DRAFT` | Met |

Status: **Pass**. BUG-003-02 (AF-117) did not appear again: the answers request returned 200.
