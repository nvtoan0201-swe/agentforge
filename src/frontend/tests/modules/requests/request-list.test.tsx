import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { MemoryRouter } from "react-router";
import { describe, expect, it } from "vitest";

import { RequestListPage } from "@/modules/requests/pages/RequestListPage";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";

import { makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

function renderAs(role: Role): string[] {
  const sorts: string[] = [];
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", makeUser(role)) }),
    ),
    http.get(`${API}/api/v1/requests`, ({ request }) => {
      sorts.push(new URL(request.url).searchParams.get("sort") ?? "");
      return HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      });
    }),
  );
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <MemoryRouter initialEntries={["/requests"]}>
          <RequestListPage />
        </MemoryRouter>
      </AuthProvider>
    </QueryClientProvider>,
  );
  return sorts;
}

describe("RequestListPage", () => {
  it("lists a client's newest requests first, so drafts are not pushed to the end", async () => {
    const sorts = renderAs("CLIENT");

    expect(await screen.findByRole("heading", { name: "My requests" })).toBeInTheDocument();
    await waitFor(() => expect(sorts.at(-1)).toBe("-createdAt"));
  });

  it("lists published requests by publication date for builders", async () => {
    const sorts = renderAs("BUILDER");

    expect(await screen.findByRole("heading", { name: "Browse requests" })).toBeInTheDocument();
    await waitFor(() => expect(sorts.at(-1)).toBe("-publishedAt"));
  });
});
