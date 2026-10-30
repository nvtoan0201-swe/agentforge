import { describe, expect, it, vi } from "vitest";

import { ApiError } from "@/shared/api/errors";
import { applyServerErrors, toFormPath } from "@/shared/lib/forms";

function validationError(details: { field: string; issue: string }[]) {
  return new ApiError(400, {
    code: "VALIDATION_FAILED",
    message: "Some fields are invalid.",
    details,
    traceId: "t1",
  });
}

describe("applyServerErrors", () => {
  it("sets each detail on its field, converting list indexes", () => {
    const setError = vi.fn();

    const applied = applyServerErrors(
      { setError },
      validationError([
        { field: "budgetCents", issue: "must be greater than 0" },
        { field: "skills[0].whenToUse", issue: "is required" },
      ]),
    );

    expect(applied).toBe(true);
    expect(setError).toHaveBeenCalledWith("budgetCents", {
      type: "server",
      message: "must be greater than 0",
    });
    expect(setError).toHaveBeenCalledWith("skills.0.whenToUse", {
      type: "server",
      message: "is required",
    });
  });

  it("leaves other errors to the caller", () => {
    const setError = vi.fn();
    const conflict = new ApiError(409, {
      code: "REQUEST_NOT_EDITABLE",
      message: "Only drafts can be edited.",
      details: [],
      traceId: "t2",
    });

    expect(applyServerErrors({ setError }, conflict)).toBe(false);
    expect(applyServerErrors({ setError }, new Error("network"))).toBe(false);
    expect(setError).not.toHaveBeenCalled();
  });

  it("converts nested paths", () => {
    expect(toFormPath("apiActions[2].parameters[0].name")).toBe("apiActions.2.parameters.0.name");
  });
});
