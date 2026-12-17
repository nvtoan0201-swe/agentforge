# 008 Test Chat Agent Setup

## Purpose
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

This file describes the agent used by the UC-008-01 test cases in [docs/test/test-cases/008-testchat.md](../../test-cases/008-testchat.md) and by the test chat part of the demo. Anyone can rebuild it on a clean database by following the steps below.

## Steps
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

1. Start from a clean seeded database (`docker compose down -v && docker compose up -d db`, `uv run alembic upgrade head`, `uv run python scripts/seed.py`). The seed project "Appointment booking assistant for a dental clinic" (`client2@agentforge.test` and `builder1@agentforge.test`) is `IN_PROGRESS` with a draft agent named "Dental clinic assistant".
2. Sign in as `builder1@agentforge.test` and open the project.
3. In **Documents**, upload [clinic-faq.md](clinic-faq.md) from this folder and wait until its status is `READY`.
4. In **Agent**, set the configuration below. Attach `clinic-faq.md` at agent level, so both skills can search it.
5. Submit the version. The project becomes `SUBMITTED` and `client2@agentforge.test` can open **Test chat**.

## Configuration
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The JSON below is the draft configuration as `PUT /projects/{projectId}/agent/draft` stores it. Replace `<clinic-faq document id>` with the id of the uploaded document. The action URL uses the reserved `example.com` domain on purpose: the test chat never sends a request to it and uses `mockResponse` instead.

```json
{
  "schemaVersion": 1,
  "name": "Dental clinic assistant",
  "description": "Answers patients about opening hours, prices and their bookings.",
  "instructions": "You are the assistant of Bright Smile Dental Clinic. Answer briefly and politely, only from the clinic's documents and the results of your actions.",
  "sampleAnswers": [
    {
      "question": "Where is the clinic?",
      "answer": "We are at 25 Nguyen Hue Street, District 1, Ho Chi Minh City."
    }
  ],
  "documentIds": ["<clinic-faq document id>"],
  "handoffRules": [
    {
      "key": "complaint",
      "condition": "The patient complains, is unhappy with a treatment, or asks to talk to a human.",
      "message": "I am sorry to hear that. A member of our team will call you today."
    }
  ],
  "apiActions": [],
  "skills": [
    {
      "key": "hours-and-prices",
      "name": "Opening hours and prices",
      "whenToUse": "The patient asks when the clinic is open, where it is, or how much a treatment costs.",
      "instructions": "Give the exact hours or price from the FAQ.",
      "documentIds": [],
      "apiActions": []
    },
    {
      "key": "booking-status",
      "name": "Booking status",
      "whenToUse": "The patient asks about an existing booking, its date or whether it is confirmed.",
      "instructions": "Ask for the booking number if it is missing, then use the booking-lookup action.",
      "documentIds": [],
      "apiActions": [
        {
          "key": "booking-lookup",
          "name": "Look up a booking",
          "description": "Returns the status, date and time of a booking.",
          "method": "GET",
          "url": "https://api.example.com/bookings/status",
          "parameters": [
            {
              "name": "bookingNumber",
              "type": "string",
              "description": "The booking number, for example B-2041",
              "required": true
            }
          ],
          "mockResponse": {
            "bookingNumber": "B-2041",
            "status": "CONFIRMED",
            "date": "2026-12-22",
            "time": "09:30"
          }
        }
      ]
    }
  ]
}
```

## Expected facts
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

The live test cases check answers against these facts from `clinic-faq.md` and the mock response:

| Fact | Value |
|---|---|
| Weekday hours | Monday to Friday, 8:00 to 17:00 |
| Saturday hours | 8:00 to 12:00 |
| Sunday | Closed |
| Check-up | 150,000 VND |
| Teeth cleaning | 300,000 VND |
| Teeth whitening | 2,500,000 VND |
| Address | 25 Nguyen Hue Street, District 1 |
| Booking B-2041 (mock) | `CONFIRMED`, 2026-12-22 at 09:30 |
| Not in the documents | Children's prices, parking, insurance, payment by card |
