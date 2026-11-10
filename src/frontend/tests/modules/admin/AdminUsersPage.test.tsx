import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type { AdminUserRecord, UserStatus } from "@/modules/admin/api";
import { AdminUsersPage } from "@/modules/admin/pages/AdminUsersPage";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const ACTIVE_CLIENT: AdminUserRecord = {
  id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
  email: "client2@agentforge.test",
  displayName: "Lan Nguyễn",
  role: "CLIENT",
  status: "ACTIVE",
  builderApprovalStatus: null,
  createdAt: "2026-11-01T08:00:00Z",
};

const BLOCKED_CLIENT: AdminUserRecord = {
  id: "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb",
  email: "spam@agentforge.test",
  displayName: "Spam Seller",
  role: "CLIENT",
  status: "BLOCKED",
  builderApprovalStatus: null,
  createdAt: "2026-11-06T08:00:00Z",
};

const ACTIVE_BUILDER: AdminUserRecord = {
  id: "cccccccc-cccc-4ccc-8ccc-cccccccccccc",
  email: "builder1@agentforge.test",
  displayName: "Minh Quang",
  role: "BUILDER",
  status: "ACTIVE",
  builderApprovalStatus: "APPROVED",
  createdAt: "2026-09-12T08:00:00Z",
};

function pageOf(items: AdminUserRecord[]) {
  return {
    data: items,
    meta: { page: 1, pageSize: 20, totalItems: items.length, totalPages: items.length ? 1 : 0 },
  };
}

describe("AdminUsersPage", () => {
  it("syncs search, role and status filters with the URL and query", async () => {
    const all = [ACTIVE_CLIENT, BLOCKED_CLIENT, ACTIVE_BUILDER];
    server.use(
      http.get(`${API}/api/v1/admin/users`, ({ request }) => {
        const params = new URL(request.url).searchParams;
        const q = params.get("q")?.toLowerCase();
        const role = params.get("role");
        const status = params.get("status");
        const filtered = all.filter(
          (u) =>
            (!q || u.email.toLowerCase().includes(q) || u.displayName.toLowerCase().includes(q)) &&
            (!role || u.role === role) &&
            (!status || u.status === status),
        );
        return HttpResponse.json(pageOf(filtered));
      }),
    );

    const router = renderAs("ADMIN", "/admin/users", "/admin/users", <AdminUsersPage />);
    const user = userEvent.setup();

    const table = await screen.findByRole("table", { name: "Users" });
    expect(within(table).getByText("Lan Nguyễn")).toBeInTheDocument();
    expect(within(table).getByText("Minh Quang")).toBeInTheDocument();

    await user.selectOptions(screen.getByLabelText("Filter by role"), "CLIENT");
    await waitFor(() => expect(router.state.location.search).toBe("?role=CLIENT"));
    await waitFor(() => expect(screen.queryByText("Minh Quang")).not.toBeInTheDocument());

    await user.selectOptions(screen.getByLabelText("Filter by status"), "ACTIVE");
    await waitFor(() => expect(router.state.location.search).toBe("?role=CLIENT&status=ACTIVE"));
    await waitFor(() => expect(screen.queryByText("Spam Seller")).not.toBeInTheDocument());

    const searchInput = screen.getByLabelText("Search users");
    await user.type(searchInput, "client2{Enter}");
    await waitFor(() =>
      expect(router.state.location.search).toBe("?role=CLIENT&status=ACTIVE&q=client2"),
    );
    expect(await screen.findByText("Lan Nguyễn")).toBeInTheDocument();
  });

  it("blocks and unblocks a user through ConfirmDialog and updates the row status", async () => {
    let currentStatus: UserStatus = "ACTIVE";
    const blocked: string[] = [];
    const unblocked: string[] = [];

    server.use(
      http.get(`${API}/api/v1/admin/users`, () =>
        HttpResponse.json(pageOf([{ ...ACTIVE_CLIENT, status: currentStatus }])),
      ),
      http.post(`${API}/api/v1/admin/users/:userId/block`, ({ params }) => {
        blocked.push(String(params.userId));
        currentStatus = "BLOCKED";
        return HttpResponse.json({ data: { ...ACTIVE_CLIENT, status: currentStatus } });
      }),
      http.post(`${API}/api/v1/admin/users/:userId/unblock`, ({ params }) => {
        unblocked.push(String(params.userId));
        currentStatus = "ACTIVE";
        return HttpResponse.json({ data: { ...ACTIVE_CLIENT, status: currentStatus } });
      }),
    );

    renderAs("ADMIN", "/admin/users", "/admin/users", <AdminUsersPage />);
    const user = userEvent.setup();

    await user.click(await screen.findByRole("button", { name: "Block" }));
    const blockDialog = await screen.findByRole("alertdialog");
    expect(within(blockDialog).getByText("Block Lan Nguyễn?")).toBeInTheDocument();
    await user.click(within(blockDialog).getByRole("button", { name: "Block user" }));

    await waitFor(() => expect(blocked).toEqual([ACTIVE_CLIENT.id]));
    const table = await screen.findByRole("table", { name: "Users" });
    await waitFor(() => expect(within(table).getByText("Blocked")).toBeInTheDocument());

    await user.click(within(table).getByRole("button", { name: "Unblock" }));
    const unblockDialog = await screen.findByRole("alertdialog");
    expect(within(unblockDialog).getByText("Unblock Lan Nguyễn?")).toBeInTheDocument();
    await user.click(within(unblockDialog).getByRole("button", { name: "Unblock user" }));

    await waitFor(() => expect(unblocked).toEqual([ACTIVE_CLIENT.id]));
    await waitFor(() => expect(within(table).getByText("Active")).toBeInTheDocument());
  });

  it("renders empty and error states with retry", async () => {
    let shouldFail = true;
    server.use(
      http.get(`${API}/api/v1/admin/users`, () => {
        if (shouldFail) {
          return HttpResponse.json(errorBody("INTERNAL_ERROR", "Server down."), { status: 500 });
        }
        return HttpResponse.json(pageOf([]));
      }),
    );

    renderAs("ADMIN", "/admin/users", "/admin/users?q=nobody", <AdminUsersPage />);
    const user = userEvent.setup();

    expect(await screen.findByText("We could not load users")).toBeInTheDocument();
    shouldFail = false;
    await user.click(screen.getByRole("button", { name: "Try again" }));

    expect(await screen.findByText("No users match")).toBeInTheDocument();
  });

  it("counts blocked users across all pages, not only the visible page", async () => {
    server.use(
      http.get(`${API}/api/v1/admin/users`, ({ request }) => {
        if (new URL(request.url).searchParams.get("status") === "BLOCKED") {
          return HttpResponse.json({
            data: [BLOCKED_CLIENT],
            meta: { page: 1, pageSize: 1, totalItems: 3, totalPages: 3 },
          });
        }
        // The visible page holds only active users.
        return HttpResponse.json({
          data: [ACTIVE_CLIENT],
          meta: { page: 1, pageSize: 20, totalItems: 30, totalPages: 2 },
        });
      }),
    );

    renderAs("ADMIN", "/admin/users", "/admin/users", <AdminUsersPage />);

    expect(await screen.findByText("3 blocked")).toBeInTheDocument();
    expect(screen.queryByText(/No new flags/)).not.toBeInTheDocument();
  });
});
