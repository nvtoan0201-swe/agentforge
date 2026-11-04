import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router";
import { describe, expect, it } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";

import type { components } from "@/shared/api/schema";
import { NewRequestPage } from "@/modules/requests/pages/NewRequestPage";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";

const request: components["schemas"]["Request"] = {
  id: "00000000-0000-0000-0000-000000000001",
  client: {
    id: "00000000-0000-0000-0000-000000000002",
    displayName: "Test client",
    role: "CLIENT",
  },
  title: null,
  description: "I need an assistant for customer support.",
  followUp: [
    { question: "Who will use the agent?", answer: null },
    { question: "Which documents should it use?", answer: null },
  ],
  brief: null,
  budgetCents: null,
  deadline: null,
  status: "DRAFT",
  proposalCount: 0,
  publishedAt: null,
  createdAt: "2026-11-04T08:00:00Z",
  updatedAt: "2026-11-04T08:00:00Z",
};

function renderPage() {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <MemoryRouter initialEntries={["/requests/new"]}>
        <NewRequestPage />
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("NewRequestPage", () => {
  it("shows pending state, then preserves content when AI retry succeeds", async () => {
    const user = userEvent.setup();
    let resolveFirst: (response: Response) => void = () => undefined;
    const firstResponse = new Promise<Response>((resolve) => {
      resolveFirst = resolve;
    });
    let createCalls = 0;

    server.use(
      http.post(`${API}/api/v1/requests`, async () => {
        createCalls += 1;
        if (createCalls === 1) return firstResponse;
        return HttpResponse.json({ data: request });
      }),
    );

    renderPage();
    const description = "I need an assistant for customer support.";
    const input = screen.getByLabelText("Your need");
    await user.type(input, description);
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(await screen.findByText("Asking the AI for follow-up questions...")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Continue" })).toBeDisabled();
    expect(input).toHaveValue(description);

    resolveFirst(HttpResponse.json({ error: errorBody("AI_UNAVAILABLE").error }, { status: 503 }));
    expect(await screen.findByText("The AI could not finish")).toBeInTheDocument();
    expect(input).toHaveValue(description);

    await user.click(screen.getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(createCalls).toBe(2));
    expect(await screen.findByRole("heading", { name: "Answer questions" })).toBeInTheDocument();
    expect(screen.getByLabelText("Who will use the agent?")).toBeInTheDocument();
  });
});