import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";

import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";
import type { Transaction, Wallet } from "@/modules/wallet/api";
import { WalletPage } from "@/modules/wallet/pages/WalletPage";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

const TOP_UP: Transaction = {
  id: "8d0f7a52-5b2c-4c7e-9a0e-0b3f6a1c2d01",
  type: "TOPUP",
  amountCents: 500_000,
  balanceAfterCents: 500_000,
  projectId: null,
  description: "Demo top-up",
  createdAt: "2026-10-23T08:00:00Z",
};

const HOLD: Transaction = {
  id: "8d0f7a52-5b2c-4c7e-9a0e-0b3f6a1c2d02",
  type: "ESCROW_HOLD",
  amountCents: -150_000,
  balanceAfterCents: 350_000,
  projectId: "1b9d6bcd-bbfd-4b2d-9b5d-ab8dfbbd4bed",
  description: "Payment held in escrow for a project",
  createdAt: "2026-10-24T08:00:00Z",
};

function page(items: Transaction[]) {
  return {
    data: items,
    meta: { page: 1, pageSize: 20, totalItems: items.length, totalPages: 1 },
  };
}

function serve(wallet: Wallet, transactions: Transaction[]) {
  server.use(
    http.get(`${API}/api/v1/wallet`, () => HttpResponse.json({ data: wallet })),
    http.get(`${API}/api/v1/wallet/transactions`, () => HttpResponse.json(page(transactions))),
  );
}

function renderWallet(role: Role = "CLIENT") {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", makeUser(role)) }),
    ),
  );
  const queryClient = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  const router = createMemoryRouter([{ path: "/wallet", element: <WalletPage /> }], {
    initialEntries: ["/wallet"],
  });
  render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
      </AuthProvider>
    </QueryClientProvider>,
  );
}

async function amountCard(title: string): Promise<HTMLElement> {
  const heading = await screen.findByRole("heading", { name: title });
  const card = heading.closest("section");
  if (!card) throw new Error(`No card around ${title}`);
  return card;
}

describe("WalletPage", () => {
  it("shows the balance, the held amount and the history newest first", async () => {
    serve({ balanceCents: 350_000, heldCents: 150_000, currency: "USD" }, [HOLD, TOP_UP]);
    renderWallet();

    const balance = await amountCard("Available balance");
    await waitFor(() => expect(balance).toHaveTextContent("$3,500.00"));
    expect(await amountCard("Held in escrow")).toHaveTextContent("$1,500.00");
    const rows = within(await screen.findByRole("table", { name: "Transactions" }))
      .getAllByRole("row")
      .slice(1);
    expect(rows).toHaveLength(2);
    expect(rows[0]).toHaveTextContent("Payment held in escrow for a project");
    expect(rows[0]).toHaveTextContent("−$1,500.00");
    expect(rows[1]).toHaveTextContent("+$5,000.00");
  });

  it("shows the empty state when there are no transactions", async () => {
    serve({ balanceCents: 0, heldCents: 0, currency: "USD" }, []);
    renderWallet();

    expect(await screen.findByText("No transactions yet")).toBeInTheDocument();
  });

  it("shows an error with a retry button when the history cannot be loaded", async () => {
    server.use(
      http.get(`${API}/api/v1/wallet`, () =>
        HttpResponse.json({ data: { balanceCents: 0, heldCents: 0, currency: "USD" } }),
      ),
      http.get(`${API}/api/v1/wallet/transactions`, () =>
        HttpResponse.json(errorBody("INTERNAL_ERROR", "Something went wrong."), { status: 500 }),
      ),
    );
    renderWallet();

    expect(await screen.findByText("We could not load your transactions")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Try again" })).toBeInTheDocument();
  });

  it("tops up the wallet and refreshes the balance", async () => {
    let balance = 1_000;
    const sent: unknown[] = [];
    server.use(
      http.get(`${API}/api/v1/wallet`, () =>
        HttpResponse.json({ data: { balanceCents: balance, heldCents: 0, currency: "USD" } }),
      ),
      http.get(`${API}/api/v1/wallet/transactions`, () => HttpResponse.json(page([]))),
      http.post(`${API}/api/v1/wallet/top-up`, async ({ request }) => {
        const body = (await request.json()) as { amountCents: number };
        sent.push(body);
        balance += body.amountCents;
        return HttpResponse.json({
          data: { balanceCents: balance, heldCents: 0, currency: "USD" },
        });
      }),
    );
    renderWallet();
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: "Top up" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.type(within(dialog).getByLabelText("Amount"), "25.50");
    await user.click(within(dialog).getByRole("button", { name: "Top up" }));

    const card = await amountCard("Available balance");
    await waitFor(() => expect(card).toHaveTextContent("$35.50"));
    expect(sent).toEqual([{ amountCents: 2_550 }]);
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
  });

  it("does not send a top-up above the limit", async () => {
    serve({ balanceCents: 0, heldCents: 0, currency: "USD" }, []);
    renderWallet();
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: "Top up" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.type(within(dialog).getByLabelText("Amount"), "10000.01");
    await user.click(within(dialog).getByRole("button", { name: "Top up" }));

    expect(
      await within(dialog).findByText("You can add at most $10,000.00 at a time."),
    ).toBeInTheDocument();
  });

  it("hides the top-up button and the held amount from builders", async () => {
    serve({ balanceCents: 135_000, heldCents: 0, currency: "USD" }, []);
    renderWallet("BUILDER");

    const card = await amountCard("Balance");
    await waitFor(() => expect(card).toHaveTextContent("$1,350.00"));
    expect(screen.queryByRole("button", { name: "Top up" })).not.toBeInTheDocument();
    expect(screen.queryByText("Held in escrow")).not.toBeInTheDocument();
  });

  it("shows an error with a retry when the wallet cannot be loaded", async () => {
    let calls = 0;
    server.use(
      http.get(`${API}/api/v1/wallet`, () => {
        calls += 1;
        return calls === 1
          ? HttpResponse.json(errorBody("NOT_FOUND", "Not found."), { status: 404 })
          : HttpResponse.json({ data: { balanceCents: 1_000, heldCents: 0, currency: "USD" } });
      }),
      http.get(`${API}/api/v1/wallet/transactions`, () => HttpResponse.json(page([]))),
    );
    renderWallet();
    const user = userEvent.setup();

    const alert = await screen.findByRole("alert");
    expect(within(alert).getByText("We could not load your wallet")).toBeInTheDocument();
    await user.click(within(alert).getByRole("button", { name: "Try again" }));

    const card = await amountCard("Available balance");
    await waitFor(() => expect(card).toHaveTextContent("$10.00"));
  });
});
