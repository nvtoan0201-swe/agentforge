# TC-003-05 Run 1

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

21/12/2026, 22:31. `main` at `c86a148` with the BUG-003-02 fix in the working tree, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "Sunrise Dental Clinic at 12 Le Loi Street is open 8:00 to 17:00, Monday to Saturday. We want an agent that answers questions about check-up prices and books appointments."

Every question was answered with "As in my description.":

1. Who will use this agent — patients calling, a receptionist, or visitors on your website?
2. Which document lists your check-up prices, and should the agent quote only those prices?
3. When should the agent hand over to a human: when a patient asks about treatments beyond check-ups, or when booking cannot be completed?

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready":

- **Title:** Sunrise Dental Clinic check-up pricing and booking assistant
- **Goal:** Build an agent for Sunrise Dental Clinic (12 Le Loi Street, open 8:00–17:00, Monday to Saturday) that answers patients' questions about check-up prices using the clinic's official price list, and books check-up appointments within clinic hours, escalating to a human whenever the request goes beyond check-ups or the booking cannot be completed.
- **Scope:** The agent may: (1) answer questions about check-up prices by quoting only the prices listed in the clinic's official check-up price list; (2) provide the clinic's address and opening hours (12 Le Loi Street, 8:00–17:00, Monday to Saturday); (3) collect the required patient details and book check-up appointments within available slots during clinic hours; (4) handle rescheduling and cancellation of check-up appointments if the booking rules provide for it; (5) hand over to a human (receptionist) when a patient asks about treatments beyond check-ups, or when a booking cannot be completed for any reason (e.g., no available slot, missing information, technical failure).
- **Documents to prepare (5):** Official check-up price list (the authoritative source for quoted prices); Clinic hours and address details (12 Le Loi Street, 8:00–17:00, Monday–Saturday); Appointment booking rules: appointment duration, allowed time slots, lead time, and cancellation/reschedule policy; Patient information required to book (e.g., name, phone number, preferred date and time, check-up type); Human escalation contact or handover procedure (receptionist phone number, transfer method, or message routing).
- **Sample questions (18):** What are your check-up prices?; How much does a basic check-up cost?; Do you offer a full dental check-up, and what does it cost?; Is there a price for a check-up for children?; What are your opening hours?; Where is your clinic located?; Can I book a check-up appointment?; What time slots are available for a check-up tomorrow?; I'd like to book a check-up for Saturday morning at 9:00.; Can I book an appointment for 12 Le Loi Street clinic?; My name is Nguyen Van A, phone 0900 000 000 — please book a check-up.; Can I reschedule or cancel my check-up appointment?; How long does a check-up appointment take?; How much does a root canal / teeth cleaning / filling / extraction / braces consultation cost?; Do you do teeth whitening?; What treatments do you offer?; Can you give me a quote for a full mouth treatment plan?; I'd like to book an appointment for a treatment other than a check-up.
- **Out of scope (8):** Quoting or estimating prices for any treatment other than check-ups; Providing medical or dental advice, diagnoses, or treatment recommendations; Discussing treatment plans, procedure details, risks, or outcomes beyond check-up appointments; Creating, modifying, or booking appointments for treatments other than check-ups; Adjusting or negotiating the official price list; Handling payments, billing, insurance claims, or refunds; Communicating with patients outside clinic hours except for asynchronous message capture to be handled by staff; Accessing, storing, or displaying patient medical records beyond the minimum details needed to complete a booking.

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The brief names "Sunrise Dental Clinic" | Met |
| 2. The brief states 8:00 to 17:00 or Monday to Saturday | Met: both |
| 3. Sample questions include one about prices or booking | Met |
| 4. No other clinic name or other opening hours | Met |

Status: **Pass**. One sample question contains an invented example patient name and phone number ("Nguyen Van A, phone 0900 000 000"); it is a sample visitor message, not a fact about the clinic.
