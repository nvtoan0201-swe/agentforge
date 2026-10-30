import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState, type FormEvent } from "react";
import { describe, expect, it, vi } from "vitest";

import { Chat, Detail, DetailSection, Form, FormSection, List, Wizard } from "@/shared/ui";

const empty = { title: "No requests yet" };

describe("List", () => {
  it("shows a busy region while the first load is pending", () => {
    const { container } = render(
      <List
        label="Requests"
        items={undefined}
        getKey={() => 1}
        renderItem={() => null}
        empty={empty}
      />,
    );
    expect(container.firstChild).toHaveAttribute("aria-busy", "true");
  });

  it("shows the empty state when there are no items", () => {
    render(
      <List label="Requests" items={[]} getKey={() => 1} renderItem={() => null} empty={empty} />,
    );
    expect(screen.getByText("No requests yet")).toBeInTheDocument();
  });

  it("shows an error with a retry button", async () => {
    const onRetry = vi.fn();
    render(
      <List
        label="Requests"
        items={undefined}
        error={{ title: "We could not load requests" }}
        onRetry={onRetry}
        getKey={() => 1}
        renderItem={() => null}
        empty={empty}
      />,
    );
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(onRetry).toHaveBeenCalledOnce();
  });

  it("renders one list item per record", () => {
    render(
      <List
        label="Requests"
        items={["a", "b"]}
        getKey={(x) => x}
        renderItem={(x) => <span>{x}</span>}
        empty={empty}
      />,
    );
    expect(screen.getByRole("list", { name: "Requests" }).children).toHaveLength(2);
  });
});

describe("Detail", () => {
  it("renders facts as a definition list and sections by title", () => {
    render(
      <Detail facts={[{ label: "Budget", value: "$1,500.00" }]}>
        <DetailSection title="Project brief">Text</DetailSection>
      </Detail>,
    );
    expect(screen.getByText("Budget").tagName).toBe("DT");
    expect(screen.getByRole("region", { name: "Project brief" })).toBeInTheDocument();
  });
});

describe("Form", () => {
  it("submits and shows the error summary", async () => {
    const onSubmit = vi.fn((e: FormEvent) => e.preventDefault());
    render(
      <Form
        onSubmit={onSubmit}
        errors={["Budget is too low."]}
        actions={<button type="submit">Save</button>}
      >
        <FormSection title="Rates">fields</FormSection>
      </Form>,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("Budget is too low.");
    await userEvent.click(screen.getByRole("button", { name: "Save" }));
    expect(onSubmit).toHaveBeenCalledOnce();
  });
});

describe("Wizard", () => {
  const steps = [
    { id: "a", label: "Describe your need" },
    { id: "b", label: "Budget and deadline" },
  ];

  function Harness({ onFinish }: { onFinish: () => void }) {
    const [current, setCurrent] = useState(0);
    return (
      <Wizard
        steps={steps}
        current={current}
        onBack={() => setCurrent(0)}
        onNext={() => (current === 1 ? onFinish() : setCurrent(1))}
        finishLabel="Publish request"
      >
        <input aria-label="Field" />
      </Wizard>
    );
  }

  it("moves forward, focuses the step title and finishes on the last step", async () => {
    const onFinish = vi.fn();
    render(<Harness onFinish={onFinish} />);
    expect(screen.queryByRole("button", { name: "Back" })).not.toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: "Continue" }));
    expect(screen.getByRole("heading", { name: "Budget and deadline" })).toHaveFocus();
    expect(screen.getByRole("listitem", { current: "step" })).toHaveTextContent(
      "Budget and deadline",
    );
    await userEvent.click(screen.getByRole("button", { name: "Publish request" }));
    expect(onFinish).toHaveBeenCalledOnce();
  });
});

describe("Chat", () => {
  it("sends on Enter and keeps Shift+Enter for a new line", async () => {
    const onSend = vi.fn();
    render(<Chat messages={[]} onSend={onSend} />);
    const box = screen.getByRole("textbox", { name: "Message" });
    await userEvent.type(box, "Hello{Shift>}{Enter}{/Shift}there{Enter}");
    expect(onSend).toHaveBeenCalledWith("Hello\nthere");
    expect(box).toHaveValue("");
  });

  it("shows sources and blocks sending when the limit is reached", () => {
    render(
      <Chat
        messages={[{ id: "1", role: "agent", text: "We open at 7:00.", sources: ["menu.pdf"] }]}
        onSend={vi.fn()}
        usage={{ used: 50, limit: 50 }}
      />,
    );
    expect(screen.getByText(/Source: menu.pdf/)).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "Message" })).toBeDisabled();
    expect(screen.getByText("You have used all 50 test messages.")).toBeInTheDocument();
  });
});
