import { cleanup, render, screen, within } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { http, HttpResponse } from "msw";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";

import { MENU_ITEMS } from "@/app/layouts/menu";
import { buildRoutes } from "@/app/router";
import { resetSession, type SessionUser } from "@/shared/auth/session";

import { makeAuthResult, makeUser } from "../fixtures";
import { API, server } from "../msw/server";

/** Menu entries whose module is implemented and no longer renders PlaceholderPage. */
const IMPLEMENTED_PAGES: Record<string, string> = {
  "/requests": "My requests",
  "/projects": "Projects",
  "/proposals": "My proposals",
  "/requests/new": "New request",
  "/skills": "Skill library",
  "/wallet": "Wallet",
  "/account": "Account settings",
  "/builder/profile": "My builder profile",
  "/admin/builders": "Builder approvals",
  "/admin/users": "Users",
  "/admin/transactions": "Transactions",
  "/admin/reports": "Reports",
  "/admin/templates": "Agent templates",
};

function renderAt(path: string, user: SessionUser) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", user) }),
    ),
    http.get(`${API}/api/v1/users/me`, () => HttpResponse.json({ data: user })),
    http.get(`${API}/api/v1/builders/:userId`, () =>
      HttpResponse.json(
        { error: { code: "NOT_FOUND", message: "Not found.", details: [], traceId: "t" } },
        { status: 404 },
      ),
    ),
    http.get(`${API}/api/v1/projects`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/proposals/mine`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/skills`, () => HttpResponse.json({ data: [] })),
    http.get(`${API}/api/v1/wallet`, () =>
      HttpResponse.json({ data: { balanceCents: 0, heldCents: 0, currency: "USD" } }),
    ),
    http.get(`${API}/api/v1/wallet/transactions`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/requests`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/admin/builders`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/admin/users`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/admin/transactions`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/admin/reports`, () =>
      HttpResponse.json({
        data: [],
        meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
      }),
    ),
    http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: [] })),
  );
  const router = createMemoryRouter(buildRoutes(), { initialEntries: [path] });
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
}

async function menuLabels(): Promise<string[]> {
  const menu = await screen.findByRole("navigation", { name: "Main menu" });
  return within(menu)
    .getAllByRole("link")
    .map((link) => link.textContent ?? "");
}

describe("app router", () => {
  it("shows the client menu", async () => {
    renderAt("/projects", makeUser("CLIENT"));

    expect(await menuLabels()).toEqual(["My requests", "Projects", "Wallet"]);
  });

  it("hides approval-only entries from a pending builder", async () => {
    renderAt("/projects", makeUser("BUILDER", { builderApprovalStatus: "PENDING" }));

    const labels = await menuLabels();
    expect(labels).not.toContain("Find work");
    expect(labels).toContain("My proposals");
  });

  it("shows the admin menu", async () => {
    renderAt("/admin/builders", makeUser("ADMIN"));

    expect(await menuLabels()).toEqual([
      "Builders",
      "Users",
      "Reports",
      "Templates",
      "Transactions",
    ]);
  });

  it("registers a page for every menu entry", async () => {
    for (const item of MENU_ITEMS) {
      const role = item.roles[0];
      if (!role) throw new Error(`Menu item ${item.label} has no role`);
      renderAt(item.to, makeUser(role));
      const heading =
        item.to === "/requests" && role === "BUILDER"
          ? "Find work"
          : item.to === "/wallet" && role === "BUILDER"
            ? "Earnings"
            : IMPLEMENTED_PAGES[item.to];
      if (heading) {
        expect(await screen.findByRole("heading", { level: 1, name: heading })).toBeInTheDocument();
      } else {
        expect(await screen.findByText(/This page is a placeholder/)).toBeInTheDocument();
      }
      cleanup();
      resetSession();
    }
  });

  it("renders the public chat page without the app layout or calling /auth/refresh", async () => {
    let refreshCalls = 0;
    server.use(
      http.post(`${API}/api/v1/auth/refresh`, () => {
        refreshCalls += 1;
        return HttpResponse.json(
          {
            error: {
              code: "AUTH_REFRESH_INVALID",
              message: "Invalid refresh token.",
              details: [],
              traceId: "t",
            },
          },
          { status: 401 },
        );
      }),
      http.get(`${API}/api/v1/public/agents/agt_abc`, () =>
        HttpResponse.json({
          data: {
            name: "Lan's Bakery",
            description: "Usually replies instantly",
            welcomeMessage: "Hi! Ask me anything.",
            available: true,
          },
        }),
      ),
    );

    const directRouter = createMemoryRouter(buildRoutes(), { initialEntries: ["/a/agt_abc"] });
    const directQueryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    render(
      <QueryClientProvider client={directQueryClient}>
        <RouterProvider router={directRouter} />
      </QueryClientProvider>,
    );

    expect(
      await screen.findByRole("heading", { level: 1, name: "Lan's Bakery" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("navigation", { name: "Main menu" })).not.toBeInTheDocument();
    expect(refreshCalls).toBe(0);

    cleanup();
    resetSession();

    const embedRouter = createMemoryRouter(buildRoutes(), {
      initialEntries: ["/a/agt_abc?embed=1&origin=https%3A%2F%2Fshop.example"],
    });
    const embedQueryClient = new QueryClient({
      defaultOptions: { queries: { retry: false } },
    });
    render(
      <QueryClientProvider client={embedQueryClient}>
        <RouterProvider router={embedRouter} />
      </QueryClientProvider>,
    );

    expect(await screen.findByText("Hi! Ask me anything.")).toBeInTheDocument();
    expect(
      screen.queryByRole("heading", { level: 1, name: "Lan's Bakery" }),
    ).not.toBeInTheDocument();
    expect(refreshCalls).toBe(0);
  });

  it("shows the not-found page for unknown paths", async () => {
    renderAt("/no-such-page", makeUser("CLIENT"));

    expect(await screen.findByText("Page not found")).toBeInTheDocument();
  });
});
