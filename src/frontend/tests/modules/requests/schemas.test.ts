import { describe, expect, it } from "vitest";

import {
  briefFormSchema,
  briefUpdateBody,
  EMPTY_BRIEF,
  tomorrowIso,
} from "@/modules/requests/schemas";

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

describe("briefFormSchema deadline", () => {
  const values = {
    title: "Support assistant",
    brief: {
      ...EMPTY_BRIEF,
      goal: "Answer customer questions.",
      sampleQuestions: ["When are you open?"],
      scope: "Opening hours.",
    },
    budgetCents: 150_000,
  };

  it("refuses today's date with the page's message", () => {
    const today = new Date().toISOString().slice(0, 10);
    const result = briefFormSchema.safeParse({ ...values, deadline: today });

    expect(result.success).toBe(false);
    expect(result.error?.issues).toEqual([
      expect.objectContaining({ path: ["deadline"], message: "Choose tomorrow or a later date." }),
    ]);
  });

  it("accepts tomorrow and an empty deadline", () => {
    expect(briefFormSchema.safeParse({ ...values, deadline: tomorrowIso() }).success).toBe(true);
    expect(briefFormSchema.safeParse({ ...values, deadline: "" }).success).toBe(true);
  });
});
