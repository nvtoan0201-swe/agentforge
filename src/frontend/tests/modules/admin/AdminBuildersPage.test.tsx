import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type { ApprovalStatus, BuilderProfileRecord } from "@/modules/admin/api";
import { AdminBuildersPage } from "@/modules/admin/pages/AdminBuildersPage";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const PENDING_BUILDER: BuilderProfileRecord = {
  user: {
    id: "11111111-1111-4111-8111-111111111111",
    displayName: "Thu Hà",
    role: "BUILDER",
  },
  headline: "RAG & clinic booking agents",
  bio: "Builds grounded assistants for clinics.",
  skills: ["Knowledge base", "Booking"],
  portfolio: [
    { title: "Clinic helper", description: "FAQ + appointments", url: "https://example.com" },
  ],
  approvalStatus: "PENDING",
  ratingAvg: 0,
  ratingCount: 0,
  updatedAt: "2026-11-06T09:00:00Z",
};

const APPROVED_BUILDER: BuilderProfileRecord = {
  user: {
    id: "22222222-2222-4222-8222-222222222222",
    displayName: "Minh Quang",
    role: "BUILDER",
  },
  headline: "Customer support automation",
  bio: null,
  skills: ["Support"],
  portfolio: [],
  approvalStatus: "APPROVED",
  ratingAvg: 4.8,
  ratingCount: 12,
  updatedAt: "2026-10-02T09:00:00Z",
};

const REJECTED_BUILDER: BuilderProfileRecord = {
  user: {
    id: "33333333-3333-4333-8333-333333333333",
    displayName: "Khang Đỗ",
    role: "BUILDER",
  },
  headline: "Order tracking assistants",
  bio: null,
  skills: ["Order tracking"],
  portfolio: [],
  approvalStatus: "REJECTED",
  ratingAvg: 0,
  ratingCount: 0,
  updatedAt: "2026-11-05T09:00:00Z",
};

function pageOf(items: BuilderProfileRecord[]) {
  return {
    data: items,
    meta: { page: 1, pageSize: 20, totalItems: items.length, totalPages: items.length ? 1 : 0 },
  };
}

describe("AdminBuildersPage", () => {
  it("switches approvalStatus in the query and URL when clicking status tabs", async () => {
    const seenQueries: (string | null)[] = [];
    const all = [PENDING_BUILDER, APPROVED_BUILDER, REJECTED_BUILDER];
    server.use(
      http.get(`${API}/api/v1/admin/builders`, ({ request }) => {
        const status = new URL(request.url).searchParams.get(
          "approvalStatus",
        ) as ApprovalStatus | null;
        seenQueries.push(status);
        const filtered = status ? all.filter((b) => b.approvalStatus === status) : all;
        return HttpResponse.json(pageOf(filtered));
      }),
    );

    const router = renderAs("ADMIN", "/admin/builders", "/admin/builders", <AdminBuildersPage />);
    const user = userEvent.setup();

    const table = await screen.findByRole("table", { name: "Builder profiles" });
    expect(within(table).getByText("Thu Hà")).toBeInTheDocument();
    expect(within(table).getByText("Minh Quang")).toBeInTheDocument();
    expect(seenQueries).toContain(null);

    // Approved row has neither Approve nor Reject; Rejected row has Approve but not Reject.
    const approvedRow = within(table).getByText("Minh Quang").closest("tr");
    const rejectedRow = within(table).getByText("Khang Đỗ").closest("tr");
    if (!approvedRow || !rejectedRow) throw new Error("Missing builder rows");
    expect(within(approvedRow).queryByRole("button")).not.toBeInTheDocument();
    expect(within(rejectedRow).getByRole("button", { name: "Approve" })).toBeInTheDocument();
    expect(within(rejectedRow).queryByRole("button", { name: "Reject" })).not.toBeInTheDocument();

    const tabs = screen.getByRole("navigation", { name: "Filter by approval status" });
    await user.click(within(tabs).getByRole("link", { name: "Pending" }));

    await waitFor(() => expect(router.state.location.search).toBe("?approvalStatus=PENDING"));
    expect(seenQueries).toContain("PENDING");
    await waitFor(() => expect(screen.queryByText("Minh Quang")).not.toBeInTheDocument());
    expect(screen.getByText("Thu Hà")).toBeInTheDocument();
  });

  it("approves and rejects a pending builder after confirming in ConfirmDialog", async () => {
    let status: ApprovalStatus = "PENDING";
    const approvedIds: string[] = [];
    const rejectedIds: string[] = [];

    server.use(
      http.get(`${API}/api/v1/admin/builders`, () =>
        HttpResponse.json(pageOf([{ ...PENDING_BUILDER, approvalStatus: status }])),
      ),
      http.post(`${API}/api/v1/admin/builders/:userId/reject`, ({ params }) => {
        rejectedIds.push(String(params.userId));
        status = "REJECTED";
        return HttpResponse.json({
          data: { ...PENDING_BUILDER, approvalStatus: status },
        });
      }),
      http.post(`${API}/api/v1/admin/builders/:userId/approve`, ({ params }) => {
        approvedIds.push(String(params.userId));
        status = "APPROVED";
        return HttpResponse.json({
          data: { ...PENDING_BUILDER, approvalStatus: status },
        });
      }),
    );

    renderAs("ADMIN", "/admin/builders", "/admin/builders", <AdminBuildersPage />);
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: "Reject" }));
    const rejectDialog = await screen.findByRole("alertdialog");
    expect(within(rejectDialog).getByText("Reject Thu Hà?")).toBeInTheDocument();
    await user.click(within(rejectDialog).getByRole("button", { name: "Reject builder" }));

    await waitFor(() => expect(rejectedIds).toEqual([PENDING_BUILDER.user.id]));
    const table = await screen.findByRole("table", { name: "Builder profiles" });
    await waitFor(() => expect(within(table).getByText("Rejected")).toBeInTheDocument());

    await user.click(within(table).getByRole("button", { name: "Approve" }));
    const approveDialog = await screen.findByRole("alertdialog");
    expect(within(approveDialog).getByText("Approve Thu Hà?")).toBeInTheDocument();
    await user.click(within(approveDialog).getByRole("button", { name: "Approve builder" }));

    await waitFor(() => expect(approvedIds).toEqual([PENDING_BUILDER.user.id]));
    await waitFor(() => expect(within(table).getByText("Approved")).toBeInTheDocument());
  });

  it("shows an error toast when rejecting returns 409 CONFLICT", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/builders`, () => HttpResponse.json(pageOf([PENDING_BUILDER]))),
      http.post(`${API}/api/v1/admin/builders/:userId/reject`, () =>
        HttpResponse.json(errorBody("CONFLICT", "Only pending profiles can be rejected."), {
          status: 409,
        }),
      ),
    );

    renderAs("ADMIN", "/admin/builders", "/admin/builders", <AdminBuildersPage />);
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: "Reject" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.click(within(dialog).getByRole("button", { name: "Reject builder" }));

    expect(await screen.findByText("Only pending profiles can be rejected.")).toBeInTheDocument();
  });

  it("renders empty and error states with retry", async () => {
    let shouldFail = true;
    server.use(
      http.get(`${API}/api/v1/admin/builders`, () => {
        if (shouldFail) {
          return HttpResponse.json(errorBody("INTERNAL_ERROR", "Database unavailable."), {
            status: 500,
          });
        }
        return HttpResponse.json(pageOf([]));
      }),
    );

    renderAs(
      "ADMIN",
      "/admin/builders",
      "/admin/builders?approvalStatus=PENDING",
      <AdminBuildersPage />,
    );
    const user = userEvent.setup();

    expect(await screen.findByText("We could not load builder profiles")).toBeInTheDocument();
    shouldFail = false;
    await user.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByText("No builder profiles match")).toBeInTheDocument();
  });

  it("counts waiting builders across all pages, not only the visible page", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/builders`, ({ request }) => {
        const status = new URL(request.url).searchParams.get("approvalStatus");
        if (status === "PENDING") {
          return HttpResponse.json({
            data: [PENDING_BUILDER],
            meta: { page: 1, pageSize: 1, totalItems: 5, totalPages: 5 },
          });
        }
        if (status === "APPROVED") {
          return HttpResponse.json({
            data: [APPROVED_BUILDER],
            meta: { page: 1, pageSize: 1, totalItems: 7, totalPages: 7 },
          });
        }
        // The visible page holds no pending builder; the others are on later pages.
        return HttpResponse.json({
          data: [APPROVED_BUILDER],
          meta: { page: 1, pageSize: 20, totalItems: 25, totalPages: 2 },
        });
      }),
    );

    renderAs("ADMIN", "/admin/builders", "/admin/builders", <AdminBuildersPage />);

    expect(await screen.findByText("5 waiting")).toBeInTheDocument();
    expect(screen.getByText("7 approved")).toBeInTheDocument();
    expect(screen.getByText(/are waiting for you/)).toHaveTextContent(
      "5 builders are waiting for you.",
    );
    expect(screen.queryByText(/All caught up/)).not.toBeInTheDocument();
  });
});
