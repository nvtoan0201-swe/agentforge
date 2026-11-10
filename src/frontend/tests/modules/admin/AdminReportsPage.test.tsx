import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { AdminReportsPage } from "@/modules/admin/pages/AdminReportsPage";
import type { ReportProject, ReportResolution, ViolationReport } from "@/modules/admin/reportsApi";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const PROJECT_1_ID = "99999999-9999-4999-8999-999999999901";
const PROJECT_2_ID = "99999999-9999-4999-8999-999999999902";

const OPEN_REPORT: ViolationReport = {
  id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaa01",
  projectId: PROJECT_1_ID,
  projectTitle: "Lan's Bakery Order Bot",
  reporter: {
    id: "11111111-1111-4111-8111-111111111101",
    displayName: "Lan Nguyễn",
    role: "CLIENT",
  },
  reason: "NON_DELIVERY",
  description: "Seven days past the agreed delivery date without a submitted agent.",
  status: "OPEN",
  resolution: null,
  resolutionNote: null,
  createdAt: "2026-11-08T09:00:00Z",
  resolvedAt: null,
};

const RESOLVED_REPORT: ViolationReport = {
  id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaa02",
  projectId: PROJECT_2_ID,
  projectTitle: "Holiday Menu Helper",
  reporter: {
    id: "11111111-1111-4111-8111-111111111102",
    displayName: "Ha Long Kayak",
    role: "CLIENT",
  },
  reason: "OTHER",
  description: "Minor misunderstanding on sample answer tone.",
  status: "RESOLVED",
  resolution: "DISMISS",
  resolutionNote: "Both sides agreed to continue revising.",
  createdAt: "2026-11-04T10:00:00Z",
  resolvedAt: "2026-11-05T14:30:00Z",
};

function makeProject(id: string, title: string, priceCents = 150000): ReportProject {
  return {
    id,
    requestId: "88888888-8888-4888-8888-888888888801",
    title,
    client: {
      id: "11111111-1111-4111-8111-111111111101",
      displayName: "Lan Nguyễn",
      role: "CLIENT",
    },
    builder: {
      id: "77777777-7777-4777-8777-777777777701",
      displayName: "Thu Hà",
      role: "BUILDER",
    },
    status: "IN_PROGRESS",
    priceCents,
    revisionCount: 1,
    revisionsLeft: 1,
    latestVersionNo: 1,
    hasOpenReport: true,
    createdAt: "2026-11-01T08:00:00Z",
    approvedAt: null,
    cancelledAt: null,
  };
}

function renderReportsPage(path = "/admin/reports") {
  return renderAs("ADMIN", "/admin/reports", path, <AdminReportsPage />);
}

describe("AdminReportsPage", () => {
  it("lists open reports first and updates the status filter in the URL", async () => {
    const user = userEvent.setup();
    const reports = [OPEN_REPORT, RESOLVED_REPORT];

    server.use(
      http.get(`${API}/api/v1/admin/reports`, ({ request }) => {
        const status = new URL(request.url).searchParams.get("status");
        const filtered = status ? reports.filter((item) => item.status === status) : reports;
        return HttpResponse.json({
          data: filtered,
          meta: {
            page: 1,
            pageSize: 20,
            totalItems: filtered.length,
            totalPages: filtered.length > 0 ? 1 : 0,
          },
        });
      }),
    );

    const router = renderReportsPage();

    const table = await screen.findByRole("table");
    const rows = within(table).getAllByRole("row");
    expect(rows).toHaveLength(3);
    const [, firstRow, secondRow] = rows;
    if (!firstRow || !secondRow) throw new Error("expected two report rows");
    expect(firstRow).toHaveTextContent("Lan's Bakery Order Bot");
    expect(within(firstRow).getByRole("button", { name: "Review" })).toBeInTheDocument();
    expect(secondRow).toHaveTextContent("Holiday Menu Helper");
    expect(within(secondRow).getByRole("button", { name: "Open" })).toBeInTheDocument();

    const tabs = screen.getByRole("navigation", { name: "Filter by report status" });
    await user.click(within(tabs).getByRole("link", { name: "Open" }));

    await waitFor(() => expect(router.state.location.search).toBe("?status=OPEN"));
    await waitFor(() => expect(screen.queryByText("Holiday Menu Helper")).not.toBeInTheDocument());
    expect(screen.getByText("Lan's Bakery Order Bot")).toBeInTheDocument();

    await user.click(within(tabs).getByRole("link", { name: "Resolved" }));
    await waitFor(() => expect(router.state.location.search).toBe("?status=RESOLVED"));
    expect(await screen.findByText("Holiday Menu Helper")).toBeInTheDocument();

    await user.click(within(tabs).getByRole("link", { name: "All" }));
    await waitFor(() => expect(router.state.location.search).toBe(""));
  });

  it("requires a decision note and confirms release, refund, and dismiss with project title and escrow amount", async () => {
    const user = userEvent.setup();
    let currentReports: ViolationReport[] = [{ ...OPEN_REPORT }];
    const resolvedCalls: unknown[] = [];

    server.use(
      http.get(`${API}/api/v1/admin/reports`, () =>
        HttpResponse.json({
          data: currentReports,
          meta: { page: 1, pageSize: 20, totalItems: currentReports.length, totalPages: 1 },
        }),
      ),
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({
          data: makeProject(PROJECT_1_ID, "Lan's Bakery Order Bot", 150000),
        }),
      ),
      http.post(`${API}/api/v1/admin/reports/:reportId/resolve`, async ({ request }) => {
        const body = (await request.json()) as { resolution: ReportResolution; note: string };
        resolvedCalls.push(body);
        const updated: ViolationReport = {
          ...OPEN_REPORT,
          status: "RESOLVED",
          resolution: body.resolution,
          resolutionNote: body.note,
          resolvedAt: "2026-11-09T12:00:00Z",
        };
        currentReports = [updated];
        return HttpResponse.json({ data: updated });
      }),
    );

    renderReportsPage();

    await user.click(await screen.findByRole("button", { name: "Review" }));

    const panel = await screen.findByRole("region", { name: "Report details" });
    expect(await within(panel).findByText("$1,500.00")).toBeInTheDocument();

    await user.click(within(panel).getByRole("button", { name: "Refund" }));
    expect(
      await within(panel).findByText("Enter a note explaining the decision."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();

    await user.type(
      within(panel).getByLabelText("Decision note"),
      "Builder missed the deadline with no submission; full refund approved.",
    );

    // Check Release confirmation dialog names project and escrow split
    await user.click(within(panel).getByRole("button", { name: "Release" }));
    const releaseDialog = await screen.findByRole("alertdialog");
    expect(releaseDialog).toHaveTextContent("Lan's Bakery Order Bot");
    expect(releaseDialog).toHaveTextContent("$1,500.00");
    expect(releaseDialog).toHaveTextContent("$1,350.00");
    expect(releaseDialog).toHaveTextContent("$150.00");
    await user.click(within(releaseDialog).getByRole("button", { name: "Cancel" }));

    // Check Dismiss confirmation dialog names project and escrow amount
    await user.click(within(panel).getByRole("button", { name: "Dismiss" }));
    const dismissDialog = await screen.findByRole("alertdialog");
    expect(dismissDialog).toHaveTextContent("Lan's Bakery Order Bot");
    expect(dismissDialog).toHaveTextContent("$1,500.00");
    await user.click(within(dismissDialog).getByRole("button", { name: "Cancel" }));

    // Confirm Refund decision
    await user.click(within(panel).getByRole("button", { name: "Refund" }));
    const refundDialog = await screen.findByRole("alertdialog");
    expect(refundDialog).toHaveTextContent("Lan's Bakery Order Bot");
    expect(refundDialog).toHaveTextContent("$1,500.00");
    await user.click(within(refundDialog).getByRole("button", { name: "Confirm refund" }));

    await waitFor(() => expect(resolvedCalls).toHaveLength(1));
    expect(resolvedCalls[0]).toEqual({
      resolution: "REFUND",
      note: "Builder missed the deadline with no submission; full refund approved.",
    });
    expect(await within(panel).findByText("Resolved · Refunded to client")).toBeInTheDocument();
  });

  it.each([
    ["REPORT_ALREADY_RESOLVED", "Another administrator already resolved this report."],
    ["PROJECT_INVALID_STATE", "The project is no longer in a disputable state."],
    ["ESCROW_NOT_HELD", "Escrow funds are no longer held for this project."],
  ])("shows 409 %s inside the panel without closing the open report", async (code, message) => {
    const user = userEvent.setup();

    server.use(
      http.get(`${API}/api/v1/admin/reports`, () =>
        HttpResponse.json({
          data: [{ ...OPEN_REPORT }],
          meta: { page: 1, pageSize: 20, totalItems: 1, totalPages: 1 },
        }),
      ),
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({
          data: makeProject(PROJECT_1_ID, "Lan's Bakery Order Bot", 150000),
        }),
      ),
      http.post(`${API}/api/v1/admin/reports/:reportId/resolve`, () =>
        HttpResponse.json(errorBody(code, message), { status: 409 }),
      ),
    );

    renderReportsPage();

    await user.click(await screen.findByRole("button", { name: "Review" }));
    const panel = await screen.findByRole("region", { name: "Report details" });
    await within(panel).findByText("$1,500.00");

    await user.type(within(panel).getByLabelText("Decision note"), "Attempting resolution.");
    await user.click(within(panel).getByRole("button", { name: "Refund" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.click(within(dialog).getByRole("button", { name: "Confirm refund" }));

    expect(await within(panel).findByText(message)).toBeInTheDocument();
    expect(within(panel).getByRole("form", { name: "Resolve report" })).toBeInTheDocument();
    expect(within(panel).getByText("Open")).toBeInTheDocument();
  });

  it("renders an empty state when no reports exist", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/reports`, () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
        }),
      ),
    );

    renderReportsPage();

    expect(await screen.findByText("No violation reports yet")).toBeInTheDocument();
  });

  it("shows an error state when loading reports fails", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/reports`, () =>
        HttpResponse.json(errorBody("INTERNAL_ERROR", "Database unavailable."), { status: 500 }),
      ),
    );

    renderReportsPage();

    expect(await screen.findByText("We could not load reports")).toBeInTheDocument();
  });

  it("counts open reports across all pages, not only the visible page", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/reports`, ({ request }) => {
        if (new URL(request.url).searchParams.get("status") === "OPEN") {
          return HttpResponse.json({
            data: [OPEN_REPORT],
            meta: { page: 1, pageSize: 1, totalItems: 4, totalPages: 4 },
          });
        }
        // The visible page holds only a resolved report.
        return HttpResponse.json({
          data: [RESOLVED_REPORT],
          meta: { page: 1, pageSize: 20, totalItems: 24, totalPages: 2 },
        });
      }),
    );

    renderReportsPage();

    expect(await screen.findByText("4 open")).toBeInTheDocument();
    expect(screen.getByText(/need a decision/)).toHaveTextContent("4 reports need a decision.");
    expect(screen.queryByText(/All caught up/)).not.toBeInTheDocument();
  });
});
