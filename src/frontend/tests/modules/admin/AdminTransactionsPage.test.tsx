import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type { AdminTransactionRecord } from "@/modules/admin/api";
import { AdminTransactionsPage } from "@/modules/admin/pages/AdminTransactionsPage";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const HOLD_TX: AdminTransactionRecord = {
  id: "tx-1",
  type: "ESCROW_HOLD",
  amountCents: -150_000,
  balanceAfterCents: 350_000,
  projectId: "44444444-4444-4444-8444-444444444444",
  description: "Escrow · Lan's Bakery bot",
  user: {
    id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
    displayName: "Lan Nguyễn",
    role: "CLIENT",
  },
  createdAt: "2026-11-07T10:00:00Z",
};

const REFUND_TX: AdminTransactionRecord = {
  id: "tx-2",
  type: "ESCROW_REFUND",
  amountCents: 150_000,
  balanceAfterCents: 500_000,
  projectId: "44444444-4444-4444-8444-444444444444",
  description: "Refund · Lan's Bakery bot",
  user: {
    id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
    displayName: "Lan Nguyễn",
    role: "CLIENT",
  },
  createdAt: "2026-11-08T10:00:00Z",
};

const PLATFORM_FEE_TX: AdminTransactionRecord = {
  id: "tx-3",
  type: "PLATFORM_FEE",
  amountCents: 6_000,
  balanceAfterCents: 6_000,
  projectId: "55555555-5555-4555-8555-555555555555",
  description: "Service fee",
  // Platform rows omit `user` per openapi.yaml and contracts/admin-api.md #10.
  createdAt: "2026-11-06T10:00:00Z",
};

describe("AdminTransactionsPage", () => {
  it("renders signed amounts and platform rows without a user, and paginates in the URL", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/transactions`, ({ request }) => {
        const page = Number(new URL(request.url).searchParams.get("page") ?? "1");
        if (page === 2) {
          return HttpResponse.json({
            data: [PLATFORM_FEE_TX],
            meta: { page: 2, pageSize: 2, totalItems: 3, totalPages: 2 },
          });
        }
        return HttpResponse.json({
          data: [REFUND_TX, HOLD_TX],
          meta: { page: 1, pageSize: 2, totalItems: 3, totalPages: 2 },
        });
      }),
    );

    const router = renderAs(
      "ADMIN",
      "/admin/transactions",
      "/admin/transactions",
      <AdminTransactionsPage />,
    );
    const user = userEvent.setup();

    const table = await screen.findByRole("table", { name: "Transactions" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows).toHaveLength(2);
    expect(rows[0]).toHaveTextContent("Lan Nguyễn");
    expect(rows[0]).toHaveTextContent("+$1,500.00");
    expect(rows[0]).toHaveTextContent("$5,000.00");
    expect(rows[1]).toHaveTextContent("−$1,500.00");
    expect(rows[1]).toHaveTextContent("$3,500.00");

    await user.click(screen.getByRole("button", { name: "Next" }));
    await waitFor(() => expect(router.state.location.search).toBe("?page=2"));

    const page2Rows = within(await screen.findByRole("table", { name: "Transactions" }))
      .getAllByRole("row")
      .slice(1);
    expect(page2Rows).toHaveLength(1);
    expect(page2Rows[0]).toHaveTextContent("Platform");
    expect(page2Rows[0]).toHaveTextContent("+$60.00");
  });

  it("applies type, user and project filters in the URL", async () => {
    const all = [REFUND_TX, HOLD_TX, PLATFORM_FEE_TX];
    server.use(
      http.get(`${API}/api/v1/admin/transactions`, ({ request }) => {
        const params = new URL(request.url).searchParams;
        const type = params.get("type");
        const userId = params.get("userId");
        const projectId = params.get("projectId");
        const filtered = all.filter(
          (t) =>
            (!type || t.type === type) &&
            (!userId || t.user?.id === userId) &&
            (!projectId || t.projectId === projectId),
        );
        return HttpResponse.json({
          data: filtered,
          meta: { page: 1, pageSize: 20, totalItems: filtered.length, totalPages: 1 },
        });
      }),
    );

    const router = renderAs(
      "ADMIN",
      "/admin/transactions",
      "/admin/transactions",
      <AdminTransactionsPage />,
    );
    const user = userEvent.setup();

    await screen.findByRole("table", { name: "Transactions" });

    await user.selectOptions(screen.getByLabelText("Type"), "ESCROW_REFUND");
    await waitFor(() => expect(router.state.location.search).toBe("?type=ESCROW_REFUND"));

    await user.type(screen.getByLabelText("User"), "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa");
    await user.type(screen.getByLabelText("Project"), "44444444-4444-4444-8444-444444444444");
    await user.click(screen.getByRole("button", { name: "Apply filters" }));

    await waitFor(() => {
      const params = new URLSearchParams(router.state.location.search);
      expect(params.get("type")).toBe("ESCROW_REFUND");
      expect(params.get("userId")).toBe("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa");
      expect(params.get("projectId")).toBe("44444444-4444-4444-8444-444444444444");
    });

    const table = await screen.findByRole("table", { name: "Transactions" });
    const rows = within(table).getAllByRole("row").slice(1);
    expect(rows).toHaveLength(1);
    expect(rows[0]).toHaveTextContent("Refund · Lan's Bakery bot");
  });

  it("renders empty and error states with retry and clear filters", async () => {
    let shouldFail = true;
    server.use(
      http.get(`${API}/api/v1/admin/transactions`, () => {
        if (shouldFail) {
          return HttpResponse.json(errorBody("INTERNAL_ERROR", "Ledger unavailable."), {
            status: 500,
          });
        }
        return HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
        });
      }),
    );

    const router = renderAs(
      "ADMIN",
      "/admin/transactions",
      "/admin/transactions?type=TOPUP",
      <AdminTransactionsPage />,
    );
    const user = userEvent.setup();

    expect(await screen.findByText("We could not load transactions")).toBeInTheDocument();
    shouldFail = false;
    await user.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByText("No transactions match")).toBeInTheDocument();
    const emptyClearButtons = screen.getAllByRole("button", { name: "Clear filters" });
    await user.click(emptyClearButtons[0] ?? screen.getByRole("button", { name: "Clear filters" }));
    await waitFor(() => expect(router.state.location.search).toBe(""));
  });

  it("counts only PLATFORM_FEE rows as service fees", async () => {
    const usageRevenue: AdminTransactionRecord = {
      ...PLATFORM_FEE_TX,
      id: "tx-4",
      type: "USAGE_REVENUE",
      amountCents: 500,
      balanceAfterCents: 6_500,
      projectId: null,
      description: "Hosted answer",
    };
    server.use(
      http.get(`${API}/api/v1/admin/transactions`, () =>
        HttpResponse.json({
          data: [usageRevenue, PLATFORM_FEE_TX],
          meta: { page: 1, pageSize: 20, totalItems: 2, totalPages: 1 },
        }),
      ),
    );

    renderAs("ADMIN", "/admin/transactions", "/admin/transactions", <AdminTransactionsPage />);

    expect(await screen.findByText("$60 fees on page")).toBeInTheDocument();
  });
});
