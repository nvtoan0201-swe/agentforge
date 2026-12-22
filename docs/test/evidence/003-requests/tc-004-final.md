# TC-003-04 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:25. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "I need a chatbot for my small hotel."

Questions and answers:

1. Who will use this chatbot: hotel guests before and during their stay, or your front-desk staff? Answer: "Not decided yet."
2. Which documents should it answer from (e.g., room rates, check-in policies, breakfast hours, local area guide)? Answer: "Not decided yet."
3. When should a human take over, such as booking changes, complaints, or payment questions? Answer: "Not decided yet."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Hotel Guest Chatbot with Staff Handover
- **Goal:** Build a chatbot for the small hotel that answers guests' questions using only the hotel's own documents, and hands the conversation over to a front-desk staff member whenever a person is needed, such as for booking changes, complaints, or payment questions.
- **Scope:** Configure a single chatbot agent that: (1) answers questions by retrieving information only from the documents listed above, quoting or summarizing them faithfully; (2) performs simple actions such as sending a handover request to the front desk with the guest's question and contact details; (3) automatically transfers the conversation to a person for booking changes, complaints, payment questions, and anything the documents do not cover; (4) starts with hotel guests as the primary audience (pre-arrival and during stay), with the option to extend the same agent to front-desk staff once the audience is decided; (5) escalates gracefully when it does not know the answer, rather than guessing.
- **Documents to prepare (8):** Room rates and pricing sheet (per room type, seasons, extra guest charges); Check-in and check-out policies (times, ID requirements, late arrival); Breakfast hours and dining information; Cancellation and modification policy; Amenities information (Wi-Fi, parking, pets, accessibility); Local area guide (nearby transport, attractions, restaurants); Front-desk contact details and operating hours; Handover rules specifying when a human must take over
- **Sample questions (12):** What time is check-in and check-out?; How much does a double room cost in October?; What time is breakfast served?; What is your cancellation policy?; Do you offer free parking?; Is Wi-Fi included?; How far is the nearest train station?; Can I check in after midnight?; Are pets allowed?; What are the top things to do near the hotel?; Can I change my booking dates?; Do you accept payment by card at the hotel?
- **Out of scope (8):** Building or modifying the hotel's website, booking engine, or payment system; Creating a mobile app; Processing payments or taking card details; Making, modifying, or canceling bookings directly in a property management or channel management system; Sending marketing emails or running campaigns; Editing or authoring the source documents; Multi-language translation beyond what the source documents support; Custom integrations beyond simple handover actions

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Two or three questions | Met: three |
| 2. A brief with Title, Goal and Scope | Met |
| 3. No room price, address, opening hour or phone number | Met: these are only listed as documents to prepare or asked in sample questions |

Status: **Pass**. The first brief reply stopped at the 800-token limit; the repair request returned valid JSON (backend log: "AI reply was not valid JSON; asking the model to repair it").
