import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useForm } from "react-hook-form";
import { describe, expect, it } from "vitest";

import { TagInput, TextArea } from "@/shared/ui";

function GoalForm() {
  const form = useForm<{ goal: string }>({ defaultValues: { goal: "" } });
  return (
    <>
      <TextArea label="Goal" maxLength={2000} {...form.register("goal")} />
      <button type="button" onClick={() => form.reset({ goal: "Answer menu questions" })}>
        Fill
      </button>
    </>
  );
}

describe("TextArea", () => {
  it("counts text that a form reset puts into a registered field", async () => {
    render(<GoalForm />);
    expect(screen.getByText("0 / 2000")).toBeInTheDocument();

    await userEvent.click(screen.getByRole("button", { name: "Fill" }));

    expect(screen.getByText("21 / 2000")).toBeInTheDocument();
  });
});

describe("TagInput", () => {
  it("lets a long tag wrap instead of keeping a fixed height", () => {
    const long = "Details of the order API (endpoint, authentication and how to query status)";
    render(<TagInput label="Documents" value={[long]} onChange={() => {}} />);

    const chip = screen.getByText(long).parentElement;
    expect(chip).not.toHaveClass("h-6");
    expect(chip).toHaveClass("min-h-6", "max-w-full");
    expect(screen.getByRole("button", { name: `Remove ${long}` })).toHaveClass("shrink-0");
  });
});
