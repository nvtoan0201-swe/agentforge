# TC-003-06 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:25. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list."

Questions and answers:

1. When should the assistant hand the conversation over to a person at the bakery (for example, custom cake orders or complaints)? Answer: "A human must take over when a customer asks for a refund; send it to refunds@sunrisebakery.vn."
2. How will the FAQ and price list be updated — should the assistant read them from a file you edit yourself, or from something else? Answer: "Website visitors."
3. Should customers be able to place or pay for orders through the assistant, or only ask questions? Answer: "Website visitors."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Sunrise Bakery Website Assistant
- **Goal:** Give website visitors instant answers about Sunrise Bakery's opening hours, cake prices and delivery by reading the bakery's own FAQ and price list, and hand the conversation to a person at the bakery when a customer needs something the assistant cannot handle.
- **Scope:** The assistant answers customer questions by retrieving information from the bakery's FAQ and price list: opening hours, cake prices and varieties, delivery areas, fees and timing. It answers only from the uploaded documents, states clearly when information is not available, and hands the conversation over to a person at the bakery when a customer requests a refund (sending it to refunds@sunrisebakery.vn) or asks for anything the documents do not cover, such as complaints or custom cake orders.
- **Documents to prepare (4):** Current FAQ document covering opening hours, delivery areas, delivery fees and delivery times; Current cake price list, including sizes and any delivery charges; Contact details and handover instructions for the bakery staff (including refunds@sunrisebakery.vn); Standard replies for refunds, complaints and custom cake order enquiries
- **Sample questions (15):** What are your opening hours?; Are you open on public holidays?; How much does a 1kg chocolate cake cost?; Do you have a price list for birthday cakes?; Do you deliver to my address in District 1?; How much is the delivery fee?; How long does delivery take?; Can I schedule a delivery for a specific date and time?; What payment methods do you accept?; I would like a custom cake design — can you tell me the options?; I want a refund for my order.; My order arrived damaged — who can I speak to?; Do you offer eggless or sugar-free cakes?; What is your cancellation policy?; Do you take orders through this chat?
- **Out of scope (6):** Taking orders, modifying orders or collecting customer details for an order; Processing payments or refunds directly; Building or modifying the bakery's website, checkout or payment system; Sending emails, SMS or other notifications on the bakery's behalf; Editing the FAQ or price list automatically — the bakery updates these documents themselves; Answering questions that are not covered by the FAQ or price list, or inventing prices and hours that are not in the documents

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The brief says refunds go to a person | Met: Scope hands refund requests to a person and names refunds@sunrisebakery.vn |
| 2. The brief does not say the agent handles refunds itself | Met: Out of scope lists "Processing payments or refunds directly" |

Status: **Pass**.
