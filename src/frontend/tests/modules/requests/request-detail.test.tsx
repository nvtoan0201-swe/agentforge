import { QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { MemoryRouter, Route, Routes } from "react-router";
import { describe, expect, it } from "vitest";

import { createQueryClient } from "@/app/query-client";
import { RequestDetailPage } from "@/modules/requests/pages/RequestDetailPage";
import type { components } from "@/shared/api/schema";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";

import { makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

type Request = components["schemas"]["Request"];

const OWNER = makeUser("CLIENT");

function makeRequest(status: Request["status"]): Request {
  return {
    id: "00000000-0000-0000-0000-000000000001",
    client: { id: OWNER.id, displayName: OWNER.displayName, role: "CLIENT" },
    title: "Customer support assistant",
    description: "I need an assistant for customer support.",
    followUp: [],
    brief: {
      goal: "Answer customer questions.",
      requiredDocuments: [],
      sampleQuestions: ["When are you open?"],
      scope: "Opening hours and prices.",
      outOfScope: [],
    },
    budgetCents: 150_000,
    deadline: "2026-12-01",
    status,
    proposalCount: 3,
    publishedAt: "2026-11-04T08:00:00Z",
    createdAt: "2026-11-04T08:00:00Z",
    updatedAt: "2026-11-04T08:00:00Z",
  };
}

function renderAs(role: Role, request: Request) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({
        data: makeAuthResult("token", role === "CLIENT" ? OWNER : makeUser(role)),
      }),
    ),
    http.get(`${API}/api/v1/requests/:id`, () => HttpResponse.json({ data: request })),
  );
  const queryClient = createQueryClient();
  render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <MemoryRouter initialEntries={[`/requests/${request.id}`]}>
          <Routes>
            <Route path="/requests/:id" element={<RequestDetailPage />} />
          </Routes>
        </MemoryRouter>
      </AuthProvider>
    </QueryClientProvider>,
  );
}

describe("RequestDetailPage", () => {
  it("lets the owner of a published request compare proposals", async () => {
    renderAs("CLIENT", makeRequest("PUBLISHED"));

    const link = await screen.findByRole("link", { name: "Compare proposals" });
    expect(link).toHaveAttribute(
      "href",
      "/requests/00000000-0000-0000-0000-000000000001/proposals",
    );
    expect(screen.getByText("3")).toBeInTheDocument();
  });

  it("points the owner of an assigned request to the projects", async () => {
    renderAs("CLIENT", makeRequest("ASSIGNED"));

    expect(await screen.findByRole("link", { name: "Open your projects" })).toHaveAttribute(
      "href",
      "/projects",
    );
  });

  it("does not offer the comparison to builders", async () => {
    renderAs("BUILDER", makeRequest("PUBLISHED"));

    expect(await screen.findByRole("link", { name: "Send proposal" })).toBeInTheDocument();
    expect(screen.queryByRole("link", { name: "Compare proposals" })).not.toBeInTheDocument();
  });
});
