import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type { ProjectNote, TestChatProject } from "@/modules/testchat/api";
import { TestChatPage } from "@/modules/testchat/pages/TestChatPage";
import type { Role } from "@/shared/auth/session";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const PROJECT_ID = "99999999-9999-4999-8999-999999999901";

function makeProject(overrides: Partial<TestChatProject> = {}): TestChatProject {
  return {
    id: PROJECT_ID,
    requestId: "88888888-8888-4888-8888-888888888801",
    title: "Lan's Bakery support bot",
    client: {
      id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
      displayName: "Lan Nguyễn",
      role: "CLIENT",
    },
    builder: {
      id: "77777777-7777-4777-8777-777777777701",
      displayName: "Minh Quang",
      role: "BUILDER",
    },
    status: "SUBMITTED",
    priceCents: 150000,
    revisionCount: 1,
    revisionsLeft: 1,
    latestVersionNo: 3,
    hasOpenReport: false,
    createdAt: "2026-11-01T08:00:00Z",
    approvedAt: null,
    cancelledAt: null,
    ...overrides,
  };
}

function makeNote(id: string, authorName: string, authorRole: Role, content: string): ProjectNote {
  return {
    id,
    author: {
      id: `${authorRole.toLowerCase()}-1`,
      displayName: authorName,
      role: authorRole,
    },
    content,
    createdAt: "2026-11-04T09:15:00Z",
  };
}

function renderForRole(role: Role, path = `/projects/${PROJECT_ID}/chat`) {
  return renderAs(role, "/projects/:id/chat", path, <TestChatPage />);
}

describe("ProjectDecisions & ProjectNotes", () => {
  it("confirms approval with 90/10 split and navigates to Delivery; handles escrow conflicts", async () => {
    const user = userEvent.setup();
    let project = makeProject({ priceCents: 150000, latestVersionNo: 3 });
    let shouldFailApprove = false;

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () => HttpResponse.json({ data: project })),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
        }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/approve`, () => {
        if (shouldFailApprove) {
          return HttpResponse.json(
            errorBody("ESCROW_NOT_HELD", "Escrow was already released or refunded."),
            { status: 409 },
          );
        }
        project = {
          ...project,
          status: "APPROVED",
          approvedAt: "2026-11-08T10:00:00Z",
        };
        return HttpResponse.json({ data: project });
      }),
    );

    const router = renderForRole("CLIENT");

    // Cancelling the confirm dialog leaves the project unchanged
    await user.click(await screen.findByRole("button", { name: "Approve and pay $1,500" }));
    const dialog = await screen.findByRole("alertdialog");
    expect(dialog).toHaveTextContent("Approve version 3 and pay?");
    expect(dialog).toHaveTextContent("$1,500.00");
    expect(dialog).toHaveTextContent("$1,350.00 (90%)");
    expect(dialog).toHaveTextContent("Minh Quang");
    expect(dialog).toHaveTextContent("$150.00 (10%)");
    await user.click(within(dialog).getByRole("button", { name: "Keep testing" }));
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();

    // Conflict surfaces clearly on the review summary card
    shouldFailApprove = true;
    await user.click(screen.getByRole("button", { name: "Approve and pay $1,500" }));
    const failDialog = await screen.findByRole("alertdialog");
    await user.click(within(failDialog).getByRole("button", { name: "Approve and pay $1,500.00" }));
    expect(await screen.findByText("Escrow was already released or refunded.")).toBeInTheDocument();

    // Confirming when held releases payment and navigates to Delivery
    shouldFailApprove = false;
    await user.click(screen.getByRole("button", { name: "Approve and pay $1,500" }));
    const confirmDialog = await screen.findByRole("alertdialog");
    await user.click(
      within(confirmDialog).getByRole("button", { name: "Approve and pay $1,500.00" }),
    );

    await waitFor(() =>
      expect(router.state.location.pathname).toBe(`/projects/${PROJECT_ID}/delivery`),
    );
    expect(await screen.findByText("Other page")).toBeInTheDocument();
  });

  it("validates revision feedback, submits request-changes, updates notes, and disables at 0 changes left", async () => {
    const user = userEvent.setup();
    let project = makeProject({ revisionCount: 1, revisionsLeft: 1 });
    let notes: ProjectNote[] = [
      makeNote("n1", "Lan Nguyễn", "CLIENT", "Menu PDF is the latest version."),
    ];

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () => HttpResponse.json({ data: project })),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
        HttpResponse.json({
          data: notes,
          meta: { page: 1, pageSize: 20, totalItems: notes.length, totalPages: 1 },
        }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/request-changes`, async ({ request }) => {
        const body = (await request.json()) as { feedback: string };
        project = { ...project, status: "REVISION_REQUESTED", revisionCount: 2, revisionsLeft: 0 };
        notes = [...notes, makeNote("n2", "Lan Nguyễn", "CLIENT", body.feedback)];
        return HttpResponse.json({ data: project });
      }),
    );

    renderForRole("CLIENT");

    const summaryCard = await screen.findByRole("region", { name: "Review summary" });
    expect(summaryCard).toHaveTextContent("1 of 2");
    await user.type(
      within(summaryCard).getByRole("textbox", { name: "Change feedback" }),
      "Please quote exact District 7 fee rules.",
    );

    // Clear inside dialog first to verify validation rejects blank feedback
    await user.click(screen.getByRole("button", { name: "Request changes" }));
    const dialog = await screen.findByRole("alertdialog");
    const dialogInput = within(dialog).getByLabelText("What should change?");
    expect(dialogInput).toHaveValue("Please quote exact District 7 fee rules.");
    expect(dialog).toHaveTextContent("1 of 2 change requests left.");

    await user.clear(dialogInput);
    await user.click(within(dialog).getByRole("button", { name: "Send change request" }));
    expect(await within(dialog).findByText("Explain what should change.")).toBeInTheDocument();

    // Provide feedback and confirm
    await user.type(dialogInput, "Include gluten-free pricing from page 2.");
    await user.click(within(dialog).getByRole("button", { name: "Send change request" }));

    await waitFor(() => expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument());
    expect(await within(summaryCard).findByText("0 of 2")).toBeInTheDocument();

    const notesSection = screen.getByRole("region", { name: "Project notes" });
    const noteItems = within(notesSection).getAllByRole("listitem");
    expect(noteItems).toHaveLength(2);
    expect(noteItems[0]).toHaveTextContent("Menu PDF is the latest version.");
    expect(noteItems[1]).toHaveTextContent("Include gluten-free pricing from page 2.");
  });

  it("surfaces REVISION_LIMIT_REACHED when the server rejects a third change request", async () => {
    const user = userEvent.setup();

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject({ revisionCount: 1, revisionsLeft: 1 }) }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
        }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/request-changes`, () =>
        HttpResponse.json(
          errorBody("REVISION_LIMIT_REACHED", "Two revision requests were already used."),
          { status: 409 },
        ),
      ),
    );

    renderForRole("CLIENT");

    await user.click(await screen.findByRole("button", { name: "Request changes" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.type(within(dialog).getByLabelText("What should change?"), "Third change attempt.");
    await user.click(within(dialog).getByRole("button", { name: "Send change request" }));

    expect(
      (await within(dialog).findAllByText("Two revision requests were already used.")).length,
    ).toBeGreaterThanOrEqual(1);
  });

  it("shows 0 changes left as disabled and handles paginated oldest-first project notes with immutable entries", async () => {
    const user = userEvent.setup();
    const seenPages: number[] = [];
    let shouldFailNote = true;

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject({ revisionCount: 2, revisionsLeft: 0 }) }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/notes`, ({ request }) => {
        const page = Number(new URL(request.url).searchParams.get("page") ?? "1");
        seenPages.push(page);
        return HttpResponse.json({
          data: [
            makeNote(`p-${page}-1`, "Lan Nguyễn", "CLIENT", `Page ${page} first note`),
            makeNote(`p-${page}-2`, "Minh Quang", "BUILDER", `Page ${page} second note`),
          ],
          meta: { page, pageSize: 20, totalItems: 25, totalPages: 2 },
        });
      }),
      http.post(`${API}/api/v1/projects/:projectId/notes`, async ({ request }) => {
        if (shouldFailNote) {
          return HttpResponse.json(errorBody("INTERNAL_ERROR", "Could not save note right now."), {
            status: 500,
          });
        }
        const body = (await request.json()) as { content: string };
        return HttpResponse.json(
          { data: makeNote("n-new", "Lan Nguyễn", "CLIENT", body.content) },
          { status: 201 },
        );
      }),
    );

    const router = renderForRole("CLIENT");

    expect(await screen.findByRole("button", { name: "No changes left" })).toBeDisabled();
    const notesSection = screen.getByRole("region", { name: "Project notes" });
    const items = await within(notesSection).findAllByRole("listitem");
    expect(items[0]).toHaveTextContent("Page 1 first note");
    expect(items[1]).toHaveTextContent("Page 1 second note");

    // Notes cannot be edited or deleted
    expect(within(notesSection).queryByRole("button", { name: /edit/i })).not.toBeInTheDocument();
    expect(within(notesSection).queryByRole("button", { name: /delete/i })).not.toBeInTheDocument();

    // Pagination updates ?notesPage=2
    await user.click(within(notesSection).getByRole("button", { name: "2" }));
    await waitFor(() => expect(router.state.location.search).toBe("?notesPage=2"));
    expect(await within(notesSection).findByText("Page 2 first note")).toBeInTheDocument();
    expect(seenPages).toContain(2);

    // Failed note add preserves draft, retry clears it
    const noteBox = within(notesSection).getByRole("textbox", { name: "Project note" });
    await user.type(noteBox, "Checked the weekend hours.");
    await user.click(within(notesSection).getByRole("button", { name: "Add note" }));
    expect(
      await within(notesSection).findByText("Could not save note right now."),
    ).toBeInTheDocument();
    expect(noteBox).toHaveValue("Checked the weekend hours.");

    shouldFailNote = false;
    await user.click(within(notesSection).getByRole("button", { name: "Add note" }));
    await waitFor(() => expect(noteBox).toHaveValue(""));
  });

  it("restricts builders to writable Project notes and never requests test chat sessions", async () => {
    const user = userEvent.setup();
    let chatCalls = 0;
    let notes = [makeNote("n1", "Lan Nguyễn", "CLIENT", "Please add District 7 pickup hours.")];

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () => {
        chatCalls += 1;
        return HttpResponse.json({ data: [] });
      }),
      http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
        HttpResponse.json({
          data: notes,
          meta: { page: 1, pageSize: 20, totalItems: notes.length, totalPages: 1 },
        }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/notes`, async ({ request }) => {
        const body = (await request.json()) as { content: string };
        const added = makeNote("n2", "Minh Quang", "BUILDER", body.content);
        notes = [...notes, added];
        return HttpResponse.json({ data: added }, { status: 201 });
      }),
    );

    renderForRole("BUILDER");

    const notesSection = await screen.findByRole("region", { name: "Project notes" });
    expect(
      await within(notesSection).findByText("Please add District 7 pickup hours."),
    ).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Open agent editor" })).toHaveAttribute(
      "href",
      `/projects/${PROJECT_ID}/agent`,
    );

    // No test chat or client approval actions for builders
    expect(
      screen.queryByRole("region", { name: "Test chat conversation" }),
    ).not.toBeInTheDocument();
    expect(screen.queryByRole("textbox", { name: "Message" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Approve/i })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Request changes/i })).not.toBeInTheDocument();

    // Builder can post a project note
    await user.type(
      within(notesSection).getByRole("textbox", { name: "Project note" }),
      "Updated District 7 hours in Version 4.",
    );
    await user.click(within(notesSection).getByRole("button", { name: "Add note" }));
    expect(
      await within(notesSection).findByText("Updated District 7 hours in Version 4."),
    ).toBeInTheDocument();
    expect(chatCalls).toBe(0);
  });

  it("shows read-only Project notes to administrators without chat or note input", async () => {
    let chatCalls = 0;

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject({ status: "DISPUTED", hasOpenReport: true }) }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () => {
        chatCalls += 1;
        return HttpResponse.json({ data: [] });
      }),
      http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
        HttpResponse.json({
          data: [makeNote("n1", "Lan Nguyễn", "CLIENT", "No updates since Friday.")],
          meta: { page: 1, pageSize: 20, totalItems: 1, totalPages: 1 },
        }),
      ),
    );

    renderForRole("ADMIN");

    const notesSection = await screen.findByRole("region", { name: "Project notes" });
    expect(within(notesSection).getByText("Read-only")).toBeInTheDocument();
    expect(await within(notesSection).findByText("No updates since Friday.")).toBeInTheDocument();
    expect(
      within(notesSection).queryByRole("textbox", { name: "Project note" }),
    ).not.toBeInTheDocument();
    expect(
      within(notesSection).queryByRole("button", { name: "Add note" }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole("region", { name: "Test chat conversation" }),
    ).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Approve/i })).not.toBeInTheDocument();
    expect(chatCalls).toBe(0);
  });
});
