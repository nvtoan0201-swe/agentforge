import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router";
import { describe, expect, it } from "vitest";
import { render, screen, waitFor } from "@testing-library/react";

import type { components } from "@/shared/api/schema";
import { NewRequestPage } from "@/modules/requests/pages/NewRequestPage";
import { AuthProvider } from "@/shared/auth/AuthProvider";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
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
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", makeUser("CLIENT")) }),
    ),
  );
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <MemoryRouter initialEntries={["/requests/new"]}>
          <NewRequestPage />
        </MemoryRouter>
      </AuthProvider>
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
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Asking the AI for follow-up questions...")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Send" })).toBeDisabled();
    expect(input).toHaveValue(description);

    resolveFirst(HttpResponse.json({ error: errorBody("AI_UNAVAILABLE").error }, { status: 503 }));
    expect(await screen.findByText("The AI could not finish")).toBeInTheDocument();
    expect(input).toHaveValue(description);

    await user.click(screen.getByRole("button", { name: "Try again" }));
    await waitFor(() => expect(createCalls).toBe(2));
    expect(await screen.findByLabelText("Who will use the agent?")).toBeInTheDocument();
  });

  it("cancels the old draft when the description changes", async () => {
    const user = userEvent.setup();
    const calls: string[] = [];
    server.use(
      http.post(`${API}/api/v1/requests`, async ({ request: httpRequest }) => {
        const body = (await httpRequest.json()) as { description: string };
        calls.push(`create:${body.description}`);
        const id = calls.length === 1 ? request.id : "00000000-0000-0000-0000-000000000009";
        return HttpResponse.json({ data: { ...request, id, description: body.description } });
      }),
      http.post(`${API}/api/v1/requests/:requestId/cancel`, ({ params }) => {
        calls.push(`cancel:${String(params.requestId)}`);
        return HttpResponse.json({ data: { ...request, status: "CANCELLED" } });
      }),
    );

    renderPage();
    const first = "I need an assistant for customer support.";
    await user.type(screen.getByLabelText("Your need"), first);
    await user.click(screen.getByRole("button", { name: "Send" }));
    await screen.findByLabelText("Who will use the agent?");

    await user.click(screen.getByRole("button", { name: "Edit" }));
    expect(screen.getByLabelText("Your need")).toHaveValue(first);
    await user.type(screen.getByLabelText("Your need"), " Also bookings.");
    await user.click(screen.getByRole("button", { name: "Send" }));
    await screen.findByLabelText("Who will use the agent?");

    expect(calls).toEqual([
      `create:${first}`,
      `cancel:${request.id}`,
      `create:${first} Also bookings.`,
    ]);
  });

  it("asks the follow-up questions one by one, then shows the brief to edit", async () => {
    const user = userEvent.setup();
    const sent: string[][] = [];
    const answered: components["schemas"]["Request"] = {
      ...request,
      title: "Support assistant",
      followUp: [
        { question: "Who will use the agent?", answer: "Customers" },
        { question: "Which documents should it use?", answer: "Price list" },
      ],
      brief: {
        goal: "Answer customer questions.",
        requiredDocuments: [],
        sampleQuestions: ["When are you open?"],
        scope: "Support questions.",
        outOfScope: [],
      },
    };
    server.use(
      http.post(`${API}/api/v1/requests`, () => HttpResponse.json({ data: request })),
      http.post(`${API}/api/v1/requests/:requestId/answers`, async ({ request: httpRequest }) => {
        sent.push(((await httpRequest.json()) as { answers: string[] }).answers);
        return HttpResponse.json({ data: answered });
      }),
    );

    renderPage();
    await user.type(
      screen.getByLabelText("Your need"),
      "I need an assistant for customer support.{Enter}",
    );
    await user.type(await screen.findByLabelText("Who will use the agent?"), "Customers{Enter}");
    expect(screen.queryByLabelText("Title")).not.toBeInTheDocument();
    await user.type(
      await screen.findByLabelText("Which documents should it use?"),
      "Price list{Enter}",
    );

    expect(await screen.findByLabelText("Title")).toHaveValue("Support assistant");
    expect(sent).toEqual([["Customers", "Price list"]]);
    expect(screen.getByRole("button", { name: "Publish request" })).toBeInTheDocument();
  });
});
