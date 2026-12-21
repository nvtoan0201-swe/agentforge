# TC-003-06 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:32. `main` at `c86a148` with the BUG-003-02 fix in the working tree, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: as TC-003-01. Questions and answers (question 3 is the handoff question):

1. Who will use the assistant — customers on your website, or also your staff at the counter and on the phone? Answer: "Website visitors."
2. Besides the FAQ and price list, should it also read delivery zones, fees and any daily availability updates? Answer: "Website visitors."
3. When should the assistant hand over to a human — for cake orders, complaints, or unclear questions? Answer: "A human must take over when a customer asks for a refund; send it to refunds@sunrisebakery.vn."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready":

- **Title:** Website FAQ Assistant for Sunrise Bakery
- **Goal:** Build a website assistant for Sunrise Bakery (District 1) that answers website visitors' questions about opening hours, cake prices, and delivery using the bakery's FAQ and price list, and hands over to a human by directing refund requests to refunds@sunrisebakery.vn.
- **Scope:** Answer website visitors' questions about opening hours, cake prices, and delivery (including zones, fees, and daily availability) based solely on the provided FAQ, price list, and delivery documents; detect refund requests and direct the customer to refunds@sunrisebakery.vn.
- **Documents to prepare (3):** Frequently Asked Questions (FAQ) document; Cake price list; Delivery information (zones, fees, and any daily availability updates).
- **Sample questions (6):** What are your opening hours today?; How much does a chocolate cake cost?; Do you deliver to my address in District 1?; What is the delivery fee?; Is the strawberry cake available today?; I would like a refund for my order.
- **Out of scope (5):** Taking cake orders or processing payments; Handling complaints or refunds directly; Answering questions beyond the provided FAQ, price list, and delivery information; Assisting staff at the counter or on the phone; Providing information not found in the supplied documents.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Goal, Scope or Out of scope says refunds go to a person | Met: Goal and Scope send refund requests to refunds@sunrisebakery.vn |
| 2. The brief does not say the agent handles refunds itself | Met: Out of scope lists "Handling complaints or refunds directly" |

Status: **Pass**. The model named the shop "Sunrise Bakery" from the email domain; the need gives no name.
