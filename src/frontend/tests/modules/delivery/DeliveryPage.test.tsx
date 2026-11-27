import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it, vi } from "vitest";

import { DeliveryPage } from "@/modules/delivery/pages/DeliveryPage";
import type { Deployment } from "@/modules/delivery/api";
import { errorBody, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const id = "project-1";
const base = API + "/api/v1/projects/" + id;
const deployment: Deployment = {
  id: "deployment-1",
  projectId: id,
  versionNo: 1,
  status: "ACTIVE",
  publicKey: "agt_demo",
  chatUrl: "https://agentforge.test/a/agt_demo",
  widgetSnippet:
    '<script src="https://agentforge.test/widget.js" data-agent="agt_demo" async></script>',
  welcomeMessage: "Welcome!",
  allowedOrigins: ["https://bakery.test"],
  dailyMessageLimit: 200,
  answersToday: 7,
  totalAnswers: 33,
  totalChargedCents: 165,
  answerPriceCents: 5,
  lastIssue: null,
  lastIssueAt: null,
  createdAt: "2026-11-25T10:00:00Z",
};

function setup(role: "CLIENT" | "BUILDER") {
  const me = makeUser(role);
  server.use(
    http.get(base, () =>
      HttpResponse.json({
        data: {
          id,
          status: "APPROVED",
          client: role === "CLIENT" ? me : { id: "client", displayName: "Lan" },
          builder: role === "BUILDER" ? me : { id: "builder", displayName: "Minh" },
        },
      }),
    ),
    http.get(base + "/reviews", () => HttpResponse.json({ data: [] })),
  );
  renderAs(role, "/projects/:id/delivery", "/projects/" + id + "/delivery", <DeliveryPage />);
}

describe("Delivery", () => {
  it("shows the client links, copies the snippet, filters handoffs and pauses the live agent", async () => {
    const user = userEvent.setup();
    const queries: string[] = [];
    let patch: unknown;
    server.use(
      http.get(base + "/deployment", () => HttpResponse.json({ data: deployment })),
      http.patch(base + "/deployment", async ({ request }) => {
        patch = await request.json();
        return HttpResponse.json({ data: { ...deployment, ...(patch as { status: string }) } });
      }),
      http.get(base + "/deployment/conversations", ({ request }) => {
        queries.push(new URL(request.url).search);
        return HttpResponse.json({
          data: [
            {
              id: "c",
              channel: "WIDGET",
              createdAt: deployment.createdAt,
              lastMessageAt: deployment.createdAt,
              handoffRequested: true,
              messageCount: 2,
            },
          ],
          meta: { page: 1, pageSize: 20, totalItems: 1, totalPages: 1 },
        });
      }),
    );
    setup("CLIENT");
    expect(await screen.findByText("Live")).toBeInTheDocument();
    expect(screen.getByText("bakery.test")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: deployment.chatUrl })).toHaveAttribute(
      "href",
      deployment.chatUrl,
    );
    await user.click(screen.getByRole("button", { name: "Copy widget code" }));
    expect(await navigator.clipboard.readText()).toBe(deployment.widgetSnippet);
    expect(screen.queryByText(/this week/i)).not.toBeInTheDocument();
    await user.click(screen.getByRole("checkbox", { name: "Handed off only" }));
    await waitFor(() =>
      expect(queries.some((value) => value.includes("handoffRequested=true"))).toBe(true),
    );
    await user.click(screen.getByRole("button", { name: "Pause agent" }));
    expect(await screen.findByText("Paused")).toBeInTheDocument();
    expect(patch).toEqual({ status: "PAUSED" });
    await user.click(screen.getByRole("button", { name: "Resume agent" }));
    expect(await screen.findByText("Live")).toBeInTheDocument();
    expect(patch).toEqual({ status: "ACTIVE" });
  });
  it("shows usage, opens a transcript, validates settings and confirms key rotation", async () => {
    const user = userEvent.setup();
    const rotate = vi.fn();
    server.use(
      http.get(base + "/deployment", () =>
        HttpResponse.json({ data: { ...deployment, lastIssue: "DAILY_LIMIT" } }),
      ),
      http.get(base + "/deployment/conversations", () =>
        HttpResponse.json({
          data: [
            {
              id: "abc",
              lastMessageAt: new Date(Date.now() - 120000).toISOString(),
              handoffRequested: false,
            },
          ],
          meta: { page: 1, pageSize: 20, totalItems: 1, totalPages: 1 },
        }),
      ),
      http.get(base + "/deployment/conversations/abc/messages", () =>
        HttpResponse.json({
          data: [{ id: "message", role: "USER", content: "Where is my order?" }],
        }),
      ),
      http.patch(base + "/deployment", () =>
        HttpResponse.json(
          {
            error: {
              ...errorBody("VALIDATION_FAILED").error,
              details: [{ field: "dailyMessageLimit", issue: "Maximum is 50." }],
            },
          },
          { status: 400 },
        ),
      ),
      http.post(base + "/deployment/rotate-key", () => {
        rotate();
        return HttpResponse.json({
          data: { ...deployment, chatUrl: "https://agentforge.test/a/replaced" },
        });
      }),
    );
    setup("CLIENT");
    expect(await screen.findByText("7 / 200")).toBeInTheDocument();
    expect(screen.getByText(/Last delivery issue: Daily answer limit/)).toBeInTheDocument();
    await screen.findByText("Answered");
    const timestamp = screen.getByRole("button", { name: /^View conversation/ });
    expect(timestamp).toHaveTextContent("2 min ago");
    await user.click(timestamp);
    expect(await screen.findByText("Where is my order?")).toBeInTheDocument();
    await user.click(screen.getByText("Deployment settings"));
    await user.click(screen.getByRole("button", { name: "Save settings" }));
    expect(await screen.findByText("Maximum is 50.")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Rotate share key" }));
    expect(rotate).not.toHaveBeenCalled();
    await user.click(screen.getByRole("button", { name: "Replace key" }));
    expect(
      await screen.findByRole("link", { name: "https://agentforge.test/a/replaced" }),
    ).toBeInTheDocument();
  });
  it("lets the builder review the client and reports a duplicate", async () => {
    const user = userEvent.setup();
    const sent = vi.fn();
    server.use(
      http.post(base + "/reviews", async ({ request }) => {
        sent(await request.json());
        return HttpResponse.json(
          errorBody("REVIEW_ALREADY_SUBMITTED", "You already reviewed this project."),
          { status: 409 },
        );
      }),
    );
    setup("BUILDER");
    await user.click(await screen.findByRole("button", { name: "Write a review" }));
    expect(screen.queryByText("Put it on your website")).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Download package" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("radio", { name: "4 stars" }));
    await user.click(screen.getByRole("button", { name: "Submit review" }));
    expect(await screen.findAllByText("You already reviewed this project.")).not.toHaveLength(0);
    expect(sent).toHaveBeenCalledWith({ rating: 4, comment: null });
  });
  it("downloads the package using the filename from the server", async () => {
    const click = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(function (
      this: HTMLAnchorElement,
    ) {
      expect(this.download).toBe("bakery-v1.zip");
    });
    const objectUrl = vi.spyOn(URL, "createObjectURL").mockReturnValue("blob:package");
    vi.spyOn(URL, "revokeObjectURL").mockImplementation(() => undefined);
    server.use(
      http.get(base + "/deployment", () => HttpResponse.json({ data: deployment })),
      http.get(base + "/deployment/conversations", () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalPages: 0, totalItems: 0 },
        }),
      ),
      http.get(
        base + "/package",
        () =>
          new HttpResponse(new Uint8Array([80, 75]), {
            headers: {
              "Content-Type": "application/zip",
              "Content-Disposition": 'attachment; filename="bakery-v1.zip"',
            },
          }),
      ),
    );
    setup("CLIENT");
    await userEvent.click(await screen.findByRole("button", { name: "Download package" }));
    await waitFor(() => expect(click).toHaveBeenCalledOnce());
    expect(objectUrl).toHaveBeenCalledOnce();
  });
  it("shows a not-found state when deployment is unavailable", async () => {
    server.use(
      http.get(base + "/deployment", () =>
        HttpResponse.json(errorBody("NOT_FOUND"), { status: 404 }),
      ),
    );
    setup("CLIENT");
    expect(await screen.findByText("Delivery not found")).toBeInTheDocument();
  });
});
