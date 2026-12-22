# TC-003-01 Final run

## Run details
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

22/12/2026, 19:24. `main` at `04a3934`, clean database, `AI_MODE=live`, model `mimo-v2.6-flash` at `https://api.xiaomimimo.com/v1`, account `client1@agentforge.test`. Steps followed on New request in Google Chrome 159 driven by a script.

## Input
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Need: "We run a small bakery in District 1. We want an assistant on our website that answers customers about opening hours, cake prices and delivery, using our FAQ and price list."

## Output
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

Three questions, shown one at a time:

1. Who will update and review the assistant's answers: you, a staff member, or a developer?
2. Besides the FAQ and price list, should the assistant also answer from other sources such as cake order forms or delivery policies?
3. When should the assistant hand over to a human, for example for custom cake orders, complaints, or payment issues?

## Check against the expected result
> Performed by: M4 - Nguyễn Minh Quân | Reviewed by: M1 - Nguyễn Văn Toàn | Edited by: M4 - Nguyễn Minh Quân

| Criterion | Result |
|---|---|
| 1. Two or three questions, one at a time | Met: three |
| 2. Each question is in English | Met |
| 3. Each question asks about something the need leaves open | Met: who reviews the answers, other sources, handoff to a person |
| 4. A `DRAFT` request exists in My requests | Met: the new request is `DRAFT` and is listed as "Untitled draft" |

Status: **Pass**.
