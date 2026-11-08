# <Functional Group> Use Cases

**Course:** CS300 - CSC13002 - Introduction to Software Engineering
**Project Assignment:** PA3-2026

<!-- Copy this file into docs/requirements/use-cases/NNN-<group>.md (or rewrite the existing file into this shape).
     Rules:
     - Keep the use-case IDs from docs/onboarding/pa3-common.md, Section 3. Do not renumber.
     - One "## UC-NNN-XX <Name>" heading per use case, in workflow order. Fields inside a use case are bold labels, not headings.
     - Alternative flows: list every way the basic flow can branch or fail, not only the common ones.
       Name them A1, A2, ... and say at which basic-flow step they start and where they end.
     - Error codes, states and limits come from openapi.yaml, api-conventions.md, state-machines.md and data-model.md. Do not invent them.
     - Leave the Prototype block to the prototype owner (M3 or M4). Keep the HTML comment so they know where to put the images. -->

## Scope
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

One short paragraph: which functional group this file covers, which actors take part, and where the use-case diagram is (`use-case-model.md`).

## UC-NNN-01 <Use Case Name>
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

**ID:** UC-NNN-01

**Actors:** Primary: <Client | Builder | Administrator | Guest | Customer>. Secondary: <AI Provider | none>.

**Description:** Two or three sentences: what the actor wants to achieve and why.

**Relationships:** Includes <UC-...>. Extended by <UC-...>. <or "None.">

**Preconditions:**

1. <What must be true before the use case starts, e.g. the client is signed in.>

**Basic Flow:**

1. The <actor> <does something>.
2. The system <responds>.
3. ...
4. The use case ends.

**Alternative Flows:**

- **A1 – <Short name>** (at step 2): <condition>.
  1. The system <...>.
  2. The use case resumes at step <N>. <or: The use case ends.>
- **A2 – <Short name>** (at step 3): <condition>.
  1. ...

**Postconditions:**

- **Success:** <state of the system after the basic flow>.
- **Failure:** <state of the system after an alternative flow that ends the use case, e.g. nothing is saved>.

**Special Requirements:** <performance, security, limits, accessibility; or "None.">

**Prototype:**

<!-- Prototype owner: add one image per screen in the basic and alternative flows, with a caption.
     ![Step 1 - Register form](prototypes/NNN/uc-nnn-01-01-register-form.png)
     *Figure NNN-01-1: What the screen shows and which flow step it belongs to.* -->

## Traceability
> Performed by: _ | Reviewed by: Nguyễn Văn Toàn | Edited by: _

| Use case | API surface | State contract | Events | Test cases |
|---|---|---|---|---|
| UC-NNN-01 | `METHOD /path` | <states> | <events or None> | <TC IDs or TODO> |
