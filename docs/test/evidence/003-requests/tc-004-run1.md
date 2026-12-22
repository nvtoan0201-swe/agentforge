# TC-003-04 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:29. `main` at `c86a148` with the BUG-003-02 fix in the working tree, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`.

The first brief call used the whole output limit and was cut off, and the repair request then returned valid JSON:

```text
AI call: task=brief prompt_tokens=271 completion_tokens=800
WARNING app.shared.ai.live: AI reply was not valid JSON; asking the model to repair it
AI call: task=brief prompt_tokens=879 completion_tokens=616
"POST /api/v1/requests/8e7fa6f5-0f51-469d-87c7-adfdcf1bd97c/answers HTTP/1.1" 200 OK
```

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "I need a chatbot for my small hotel."

Every question was answered with "Not decided yet.":

1. Who will use the chatbot: guests, staff, or both?
2. What documents should it answer from (room descriptions, FAQ, prices, house rules)?
3. When should a human take over, for example bookings, complaints, or refunds?

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready":

- **Title:** Hotel Guest Information Chatbot
- **Goal:** Build a chatbot for the small hotel that instantly answers guests' common questions about rooms, prices, amenities, house rules, and check-in/out, and hands off to a human staff member whenever a request involves bookings, payments, complaints, or refunds. Until the client confirms otherwise, the bot targets guests first (staff use deferred), answers only from approved hotel documents, and escalates by handing the conversation to staff contact channels rather than taking action itself.
- **Scope:** Guest-facing chatbot deployed on the hotel website (and optionally WhatsApp or similar messaging channel) that answers questions strictly from the approved documents listed above; provides pricing, house rules, and policy information; collects the guest's question and contact details before escalating; follows a simple decision flow that routes booking requests, complaints, and refund requests to a human with a handover summary; supports a small set of default languages confirmed with the client; includes a fallback for out-of-scope or unknown questions that gives the guest a way to reach staff.
- **Documents to prepare (8):** Hotel FAQ / frequently asked questions; Room descriptions and photos list; Price list and seasonal rates; House rules (quiet hours, pets, smoking, visitors); Check-in and check-out policies and hours; Amenities and services list (Wi-Fi, parking, breakfast, etc.); Contact and escalation details (phone, email, staff on-duty channel) for human handover; Draft escalation policy confirming what must go to a human (bookings, complaints, refunds).
- **Sample questions (20):** What time is check-in and check-out?; Do you have any rooms available this weekend?; How much does a double room cost per night?; Is breakfast included in the rate?; Do you offer free Wi-Fi?; Is parking available and does it cost extra?; Are pets allowed?; Can I bring guests to my room?; What is your cancellation policy?; How do I get from the airport to the hotel?; What amenities are in the room?; Is the hotel non-smoking?; What are the quiet hours?; Can I request an early check-in?; Where can I leave my luggage after check-out?; How do I contact the front desk?; Do you have accessible or wheelchair-friendly rooms?; I want to change my booking — can you do that for me?; I have a problem with my room — who should I speak to?; Can I get a refund for my cancelled stay?
- **Out of scope (8):** Making, modifying, or confirming actual reservations or taking payment; Processing refunds, cancellations, or issuing invoices; Resolving complaints or making compensation decisions; Internal staff tools, housekeeping, or property management system integration; Accessing live room availability or calendar systems; Answering from any source other than the approved documents; Marketing content generation, reviews management, or social media posting; Legal, medical, or emergency advice beyond providing the hotel's emergency contact number.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Two or three questions appear | Met: three |
| 2. A brief appears with Title, Goal and Scope | Met |
| 3. No room price, address, opening hour or phone number | Met: prices, hours and phone appear only as documents to prepare or as questions, never as values |

Status: **Pass**. The brief adds assumptions the client did not make (guests first, an optional WhatsApp channel), but states them as defaults to confirm; no criterion covers this.
