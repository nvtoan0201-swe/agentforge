import { describe, expect, it } from "vitest";

import { formatDate } from "@/shared/lib/dates";
import { formatCents } from "@/shared/lib/money";

describe("formatting", () => {
  it("formats a date-only value without shifting the day", () => {
    expect(formatDate("2026-11-30")).toBe("Nov 30, 2026");
  });

  it("formats integer cents as dollars", () => {
    expect(formatCents(150000)).toBe("$1,500.00");
  });
});
