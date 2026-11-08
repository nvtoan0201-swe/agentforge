import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import type { ReactNode } from "react";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it, vi } from "vitest";

import type { Project, Proposal } from "@/modules/proposals/api";
import { CompareProposalsPage } from "@/modules/proposals/pages/CompareProposalsPage";
import { MyProposalsPage } from "@/modules/proposals/pages/MyProposalsPage";
import { ProjectListPage } from "@/modules/proposals/pages/ProjectListPage";
import { ProjectOverviewPage } from "@/modules/proposals/pages/ProjectOverviewPage";
import { SubmitProposalPage } from "@/modules/proposals/pages/SubmitProposalPage";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

const REQUEST = "11111111-1111-4111-8111-111111111111";
const PROPOSAL = "22222222-2222-4222-8222-222222222222";
const PROJECT = "33333333-3333-4333-8333-333333333333";
const offer: Proposal = {
  id: PROPOSAL,
  requestId: REQUEST,
  requestTitle: "Bakery assistant",
  builder: {
    user: { id: "builder", displayName: "Builder One", role: "BUILDER" },
    headline: "FAQ specialist",
    skills: ["RAG"],
    ratingAvg: 4.5,
    ratingCount: 2,
  },
  coverLetter: "I will build an assistant grounded in your documents.",
  priceCents: 150000,
  estimatedDays: 14,
  status: "SUBMITTED",
  createdAt: "2026-11-05T08:00:00Z",
};
const project: Project = {
  id: PROJECT,
  requestId: REQUEST,
  title: "Bakery assistant",
  client: makeUser("CLIENT"),
  builder: offer.builder.user,
  priceCents: 150000,
  status: "IN_PROGRESS",
  revisionCount: 0,
  revisionsLeft: 2,
  latestVersionNo: 0,
  hasOpenReport: false,
  createdAt: "2026-11-05T08:00:00Z",
  approvedAt: null,
  cancelledAt: null,
};
function paged<T>(items: T[]) {
  return {
    data: items,
    meta: { page: 1, pageSize: 20, totalItems: items.length, totalPages: items.length ? 1 : 0 },
  };
}
function show(role: Role, path: string, pattern: string, element: ReactNode) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("test-token", makeUser(role)) }),
    ),
  );
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  const router = createMemoryRouter(
    [
      { path: pattern, element },
      { path: "*", element: <p>Destination</p> },
    ],
    { initialEntries: [path] },
  );
  render(
    <QueryClientProvider client={client}>
      <AuthProvider>
        <RouterProvider router={router} />
      </AuthProvider>
    </QueryClientProvider>,
  );
  return router;
}

describe("Proposals and projects", () => {
  it("validates and submits integer cents then opens my proposals", async () => {
    const sent = vi.fn();
    server.use(
      http.get(`${API}/api/v1/requests/${REQUEST}`, () =>
        HttpResponse.json({
          data: { id: REQUEST, title: "Bakery assistant", status: "PUBLISHED" },
        }),
      ),
      http.post(`${API}/api/v1/requests/${REQUEST}/proposals`, async ({ request }) => {
        sent(await request.json());
        return HttpResponse.json({ data: offer }, { status: 201 });
      }),
    );
    const router = show(
      "BUILDER",
      `/requests/${REQUEST}/propose`,
      "/requests/:id/propose",
      <SubmitProposalPage />,
    );
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "Send proposal" }));
    expect(await screen.findByText("Write at least 20 characters.")).toBeInTheDocument();
    expect(sent).not.toHaveBeenCalled();
    await user.type(screen.getByLabelText("Cover letter"), offer.coverLetter);
    await user.clear(screen.getByLabelText("Price"));
    await user.type(screen.getByLabelText("Price"), "1500.25");
    await user.click(screen.getByRole("button", { name: "Send proposal" }));
    await waitFor(() =>
      expect(sent).toHaveBeenCalledWith({
        coverLetter: offer.coverLetter,
        priceCents: 150025,
        estimatedDays: 14,
      }),
    );
    await waitFor(() => expect(router.state.location.pathname).toBe("/proposals"));
  });

  it("confirms the exact escrow price and links to top-up on insufficient balance", async () => {
    const select = vi.fn();
    server.use(
      http.get(`${API}/api/v1/requests/${REQUEST}/proposals`, () =>
        HttpResponse.json(paged([offer])),
      ),
      http.post(`${API}/api/v1/proposals/${PROPOSAL}/select`, () => {
        select();
        return HttpResponse.json(errorBody("WALLET_INSUFFICIENT_BALANCE", "Balance too low."), {
          status: 409,
        });
      }),
    );
    show(
      "CLIENT",
      `/requests/${REQUEST}/proposals`,
      "/requests/:id/proposals",
      <CompareProposalsPage />,
    );
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: /^Hire / }));
    const dialog = screen.getByRole("alertdialog");
    expect(dialog).toHaveTextContent("$1,500.00 will be held in escrow");
    expect(select).not.toHaveBeenCalled();
    await user.click(within(dialog).getByRole("button", { name: "Select and hold payment" }));
    expect(await screen.findByRole("link", { name: "Top up your wallet" })).toHaveAttribute(
      "href",
      "/wallet",
    );
  });

  it("navigates to the created project after selecting", async () => {
    server.use(
      http.get(`${API}/api/v1/requests/${REQUEST}/proposals`, () =>
        HttpResponse.json(paged([offer])),
      ),
      http.post(`${API}/api/v1/proposals/${PROPOSAL}/select`, () =>
        HttpResponse.json({ data: project }),
      ),
    );
    const router = show(
      "CLIENT",
      `/requests/${REQUEST}/proposals`,
      "/requests/:id/proposals",
      <CompareProposalsPage />,
    );
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: /^Hire / }));
    await user.click(screen.getByRole("button", { name: "Select and hold payment" }));
    await waitFor(() => expect(router.state.location.pathname).toBe(`/projects/${PROJECT}`));
  });

  it("withdraws only a submitted proposal", async () => {
    let current = offer;
    server.use(
      http.get(`${API}/api/v1/proposals/mine`, () => HttpResponse.json(paged([current]))),
      http.post(`${API}/api/v1/proposals/${PROPOSAL}/withdraw`, () => {
        current = { ...offer, status: "WITHDRAWN" };
        return HttpResponse.json({ data: current });
      }),
    );
    show("BUILDER", "/proposals", "/proposals", <MyProposalsPage />);
    const user = userEvent.setup();
    await user.click(await screen.findByRole("button", { name: "Withdraw" }));
    expect(screen.getByRole("alertdialog")).toHaveTextContent("cannot submit another proposal");
    await user.click(screen.getByRole("button", { name: "Withdraw proposal" }));
    await waitFor(() =>
      expect(screen.queryByRole("button", { name: "Withdraw" })).not.toBeInTheDocument(),
    );
  });

  it("shows project links and refunds only after confirmation", async () => {
    let current = project;
    const refund = vi.fn();
    server.use(
      http.get(`${API}/api/v1/projects/${PROJECT}`, () => HttpResponse.json({ data: current })),
      http.post(`${API}/api/v1/projects/${PROJECT}/cancel`, () => {
        refund();
        current = { ...project, status: "CANCELLED" };
        return HttpResponse.json({ data: current });
      }),
    );
    server.use(
      http.get(`${API}/api/v1/projects/${PROJECT}/documents`, () =>
        HttpResponse.json({ data: [] }),
      ),
    );
    show("CLIENT", `/projects/${PROJECT}`, "/projects/:id", <ProjectOverviewPage />);
    const user = userEvent.setup();
    await screen.findByRole("button", { name: "Cancel project" });
    expect(screen.getByRole("link", { name: "Agent" })).toHaveAttribute(
      "href",
      `/projects/${PROJECT}/agent`,
    );
    await user.click(screen.getByRole("button", { name: "Cancel project" }));
    expect(screen.getByRole("alertdialog")).toHaveTextContent("$1,500.00 will be refunded");
    expect(refund).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Cancel and refund" }));
    await waitFor(() =>
      expect(screen.queryByRole("button", { name: "Cancel project" })).not.toBeInTheDocument(),
    );
    expect(refund).toHaveBeenCalledOnce();
  });

  it("does not offer cancellation after a submitted version", async () => {
    server.use(
      http.get(`${API}/api/v1/projects/${PROJECT}`, () =>
        HttpResponse.json({ data: { ...project, latestVersionNo: 1, status: "SUBMITTED" } }),
      ),
    );
    server.use(
      http.get(`${API}/api/v1/projects/${PROJECT}/documents`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.get(`${API}/api/v1/projects/${PROJECT}/agent`, () =>
        HttpResponse.json({
          data: {
            projectId: PROJECT,
            templateId: null,
            draftConfig: null,
            latestVersionNo: 1,
            versions: [{ versionNo: 1, status: "SUBMITTED", submittedAt: "2026-11-06T08:00:00Z" }],
            updatedAt: "2026-11-06T08:00:00Z",
          },
        }),
      ),
      http.get(`${API}/api/v1/projects/${PROJECT}/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
    );
    show("CLIENT", `/projects/${PROJECT}`, "/projects/:id", <ProjectOverviewPage />);
    expect(
      await screen.findByRole("button", { name: "Approve and pay $1,500.00" }),
    ).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Cancel project" })).not.toBeInTheDocument();
  });

  it("shows a useful empty project list", async () => {
    server.use(http.get(`${API}/api/v1/projects`, () => HttpResponse.json(paged([]))));
    show("CLIENT", "/projects", "/projects", <ProjectListPage />);
    expect(await screen.findByText("No projects found")).toBeInTheDocument();
  });
});
