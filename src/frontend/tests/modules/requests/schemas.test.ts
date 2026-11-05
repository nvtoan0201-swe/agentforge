import { describe, expect, it } from "vitest";

import { briefUpdateBody, EMPTY_BRIEF } from "@/modules/requests/schemas";

describe("briefUpdateBody", () => {
  it("sends null for cleared fields so the server clears them", () => {
    expect(
      briefUpdateBody({ title: "   ", brief: EMPTY_BRIEF, budgetCents: null, deadline: "" }),
    ).toEqual({ title: null, brief: EMPTY_BRIEF, budgetCents: null, deadline: null });
  });

  it("sends trimmed values when fields are set", () => {
    expect(
      briefUpdateBody({
        title: " Support assistant ",
        brief: EMPTY_BRIEF,
        budgetCents: 150_000,
        deadline: "2026-12-01",
      }),
    ).toEqual({
      title: "Support assistant",
      brief: EMPTY_BRIEF,
      budgetCents: 150_000,
      deadline: "2026-12-01",
    });
  });
});
