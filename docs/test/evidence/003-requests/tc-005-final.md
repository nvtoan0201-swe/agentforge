# TC-003-05 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:24. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "Sunrise Dental Clinic at 12 Le Loi Street is open 8:00 to 17:00, Monday to Saturday. We want an agent that answers questions about check-up prices and books appointments."

Questions and answers:

1. Who will use this agent — patients calling the clinic, a receptionist at the front desk, or both? Answer: "As in my description."
2. Which documents should it answer price questions from (current price list, insurance rates, or a website page)? Answer: "As in my description."
3. When should a human take over, such as for complex procedures, cancellations, or booking conflicts? Answer: "As in my description."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

"Brief ready", status `DRAFT`:

- **Title:** Sunrise Dental Clinic Check-Up Price and Appointment Booking Agent
- **Goal:** Give patients who contact Sunrise Dental Clinic at 12 Le Loi Street fast, accurate answers about check-up prices and clinic hours (8:00-17:00, Monday to Saturday), and let them book an appointment through a simple booking action, escalating to a person when needed.
- **Scope:** Answer price questions strictly from the provided price list; answer questions about location and opening hours; collect patient name, contact details, preferred date/time and reason for visit; perform a simple appointment booking action using the clinic's available slots; confirm the booking details back to the patient; hand over to a human receptionist for complex procedure pricing, cancellations, rescheduling, booking conflicts and anything not covered by the documents.
- **Documents to prepare (4):** Current check-up and dental price list; Clinic information sheet: address at 12 Le Loi Street, opening hours 8:00-17:00 Monday to Saturday, contact details; Appointment booking rules: available time slots, lead time, how many patients per slot, cancellation and rescheduling policy; Escalation policy: when to hand over to a receptionist (complex procedures, cancellations, booking conflicts)
- **Sample questions (10):** How much does a check-up cost at Sunrise Dental Clinic?; How much is a dental cleaning / scaling?; What are your opening hours?; Where is the clinic located?; Can I book an appointment for a check-up?; I need to book an appointment tomorrow morning, is there a slot?; I need to cancel or reschedule my appointment; How much does a filling cost?; Do you have a price list for other procedures?; Is the clinic open on Sunday?
- **Out of scope (7):** Building or changing a website, mobile app or online booking page; Processing payments, deposits or insurance claims; Providing dental or medical advice, diagnoses or treatment recommendations; Quoting prices not present in the price list, or negotiating/discounting prices; Managing staff schedules or internal clinic operations; Modifying the price list, hours or booking rules — these must be updated by the clinic; Any work outside the agent: integrations with external booking systems, SMS/email marketing, or multi-clinic support

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. The brief names "Sunrise Dental Clinic" | Met |
| 2. The brief states 8:00 to 17:00 or Monday to Saturday | Met: both |
| 3. Sample questions include one about prices or booking | Met |
| 4. No other clinic name or other opening hours | Met |

Status: **Pass**.
