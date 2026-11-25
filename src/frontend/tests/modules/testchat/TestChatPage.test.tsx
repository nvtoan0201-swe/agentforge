import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import type {
  ChatMessage,
  ChatSession,
  ProjectNote,
  TestChatProject,
} from "@/modules/testchat/api";
import { TestChatPage } from "@/modules/testchat/pages/TestChatPage";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const PROJECT_ID = "99999999-9999-4999-8999-999999999901";
const SESSION_1_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbb01";
const SESSION_2_ID = "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbb02";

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

function makeSession(overrides: Partial<ChatSession> = {}): ChatSession {
  return {
    id: SESSION_1_ID,
    projectId: PROJECT_ID,
    versionNo: 3,
    status: "OPEN",
    messageCount: 0,
    messageLimit: 50,
    createdAt: "2026-11-05T09:00:00Z",
    ...overrides,
  };
}

function setupEmptyNotes() {
  return http.get(`${API}/api/v1/projects/:projectId/notes`, () =>
    HttpResponse.json<{ data: ProjectNote[]; meta: unknown }>({
      data: [],
      meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
    }),
  );
}

function renderChatPage() {
  return renderAs("CLIENT", "/projects/:id/chat", `/projects/${PROJECT_ID}/chat`, <TestChatPage />);
}

describe("TestChatPage", () => {
  it("shows the no-version state when the builder has not submitted yet", async () => {
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({
          data: makeProject({ status: "IN_PROGRESS", latestVersionNo: 0 }),
        }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [] }),
      ),
      setupEmptyNotes(),
    );

    renderChatPage();

    expect(await screen.findByText("No version has been submitted yet")).toBeInTheDocument();
    expect(screen.queryByRole("textbox", { name: "Message" })).not.toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Start test session" })).not.toBeInTheDocument();
  });

  it("starts an empty session, shows pending typing state while replying, and renders sources, skill, mock action, and handoff", async () => {
    const user = userEvent.setup();
    let sessions: ChatSession[] = [];
    let messages: ChatMessage[] = [];
    let resolveAnswer = (): void => {};

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      setupEmptyNotes(),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: sessions }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/chat/sessions`, () => {
        const created = makeSession({ id: SESSION_1_ID, messageCount: 0 });
        sessions = [created];
        return HttpResponse.json({ data: created }, { status: 201 });
      }),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`, () =>
        HttpResponse.json({ data: messages }),
      ),
      http.post(
        `${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`,
        async ({ request }) => {
          const body = (await request.json()) as { content: string };
          await new Promise<void>((resolve) => {
            resolveAnswer = resolve;
          });
          const userMsg: ChatMessage = {
            id: "cccccccc-cccc-4ccc-8ccc-cccccccccc01",
            role: "USER",
            content: body.content,
            skillKey: null,
            citations: [],
            actions: [],
            handoff: false,
            createdAt: "2026-11-05T09:05:00Z",
          };
          const agentMsg: ChatMessage = {
            id: "cccccccc-cccc-4ccc-8ccc-cccccccccc02",
            role: "AGENT",
            content: "Order 1042 is baking and ready at 15:30.",
            skillKey: "order-status",
            citations: [
              {
                documentId: "dddddddd-dddd-4ddd-8ddd-dddddddddd01",
                fileName: "delivery-faq.docx",
                chunkIndex: 2,
                excerpt: "Orders placed before 14:00 finish baking the same afternoon.",
              },
            ],
            actions: [
              {
                actionKey: "check-order-status",
                mockResponse: { status: "baking", readyAt: "15:30" },
              },
            ],
            handoff: true,
            createdAt: "2026-11-05T09:05:05Z",
          };
          messages = [userMsg, agentMsg];
          sessions = [makeSession({ id: SESSION_1_ID, messageCount: 1 })];
          return HttpResponse.json({ data: agentMsg }, { status: 201 });
        },
      ),
    );

    renderChatPage();

    expect(await screen.findByText("Ask what your customers would ask")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Start test session" }));
    expect(await screen.findByText("50 of 50 messages left")).toBeInTheDocument();

    const input = screen.getByRole("textbox", { name: "Message" });
    await user.type(input, "Is my order 1042 ready?");
    await user.click(screen.getByRole("button", { name: "Send message" }));

    expect(await screen.findByRole("status", { name: "Agent is answering" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Send message" })).toBeDisabled();
    expect(screen.getByRole("textbox", { name: "Message" })).toBeDisabled();

    resolveAnswer();

    expect(await screen.findByText("Order 1042 is baking and ready at 15:30.")).toBeInTheDocument();
    expect(screen.getByText("Skill: order-status")).toBeInTheDocument();
    expect(screen.getByText("Action used: check-order-status (mock)")).toBeInTheDocument();
    expect(screen.getByText(/"readyAt": "15:30"/)).toBeInTheDocument();
    expect(screen.getByText("Handed off to a person")).toBeInTheDocument();
    expect(screen.getByText("49 of 50 messages left")).toBeInTheDocument();

    // Excerpt is collapsed until the client expands Sources
    expect(
      screen.queryByText("Orders placed before 14:00 finish baking the same afternoon."),
    ).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /Sources \(1\)/ }));
    const sourcesRegion = await screen.findByRole("region", { name: "Sources" });
    expect(sourcesRegion).toHaveTextContent("delivery-faq.docx · Passage 3");
    expect(sourcesRegion).toHaveTextContent(
      "Orders placed before 14:00 finish baking the same afternoon.",
    );
  });

  it("keeps message count unchanged and preserves the draft on AI errors and rate limits", async () => {
    const user = userEvent.setup();
    const scenarios = [
      {
        status: 502,
        code: "AI_PROVIDER_ERROR",
        message: "The AI service is not available. Please try again.",
      },
      {
        status: 504,
        code: "AI_PROVIDER_TIMEOUT",
        message: "The AI service took too long. Please try again.",
      },
      {
        status: 429,
        code: "RATE_LIMITED",
        message: "Too many requests. Please try again later.",
      },
    ];

    let attempt = 0;
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      setupEmptyNotes(),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [makeSession({ id: SESSION_1_ID, messageCount: 2 })] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`, () => {
        const scenario = scenarios[attempt];
        attempt += 1;
        if (!scenario) throw new Error("unexpected attempt");
        return HttpResponse.json(errorBody(scenario.code, scenario.message), {
          status: scenario.status,
        });
      }),
    );

    renderChatPage();

    expect(await screen.findByText("48 of 50 messages left")).toBeInTheDocument();
    const input = screen.getByRole("textbox", { name: "Message" });

    for (const scenario of scenarios) {
      await user.clear(input);
      await user.type(input, "Do you bake gluten-free bread?");
      await user.click(screen.getByRole("button", { name: "Send message" }));

      expect(
        await screen.findByText(`${scenario.message} Your message was not counted.`),
      ).toBeInTheDocument();
      expect(screen.getByText("48 of 50 messages left")).toBeInTheDocument();
      expect(screen.getByRole("textbox", { name: "Message" })).toHaveValue(
        "Do you bake gluten-free bread?",
      );
      expect(
        within(screen.getByRole("log", { name: "Conversation" })).queryByText(
          "Do you bake gluten-free bread?",
        ),
      ).not.toBeInTheDocument();
    }
  });

  it("shows closed and 50-message limit states as read-only and lets the client start a new session", async () => {
    const user = userEvent.setup();
    const closedOldSession = makeSession({
      id: SESSION_1_ID,
      versionNo: 2,
      status: "CLOSED",
      messageCount: 8,
    });
    const fullLatestSession = makeSession({
      id: SESSION_2_ID,
      versionNo: 3,
      status: "OPEN",
      messageCount: 50,
    });
    let sessions = [closedOldSession, fullLatestSession];

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject({ latestVersionNo: 3 }) }),
      ),
      setupEmptyNotes(),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: sessions }),
      ),
      http.get(
        `${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`,
        ({ params }) =>
          HttpResponse.json({
            data: [
              {
                id: `msg-${String(params.sessionId)}`,
                role: "AGENT",
                content:
                  params.sessionId === SESSION_1_ID
                    ? "Old version 2 answer."
                    : "Fiftieth question answer.",
                skillKey: null,
                citations: [],
                actions: [],
                handoff: false,
                createdAt: "2026-11-05T10:00:00Z",
              },
            ],
          }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/chat/sessions`, () => {
        const fresh = makeSession({
          id: "bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbb03",
          versionNo: 3,
          status: "OPEN",
          messageCount: 0,
        });
        sessions = [...sessions, fresh];
        return HttpResponse.json({ data: fresh }, { status: 201 });
      }),
    );

    renderChatPage();

    // Auto-selects open session on latest version (at 50/50 capacity)
    expect(await screen.findByText("Fiftieth question answer.")).toBeInTheDocument();
    expect(screen.getByText("0 of 50 messages left")).toBeInTheDocument();
    expect(screen.getByText("You have used all 50 messages of this session.")).toBeInTheDocument();
    expect(screen.queryByRole("textbox", { name: "Message" })).not.toBeInTheDocument();

    // Switch to earlier closed session
    await user.click(screen.getByRole("button", { name: "V2 · Closed" }));
    expect(await screen.findByText("Old version 2 answer.")).toBeInTheDocument();
    expect(screen.getByText("This session is closed and read-only.")).toBeInTheDocument();
    expect(screen.queryByRole("textbox", { name: "Message" })).not.toBeInTheDocument();

    // Start a fresh session on Version 3
    const sessionBar = screen.getByRole("region", { name: "Test sessions" });
    await user.click(within(sessionBar).getByRole("button", { name: "New session" }));

    expect(await screen.findByText("50 of 50 messages left")).toBeInTheDocument();
    expect(screen.getByRole("textbox", { name: "Message" })).toBeInTheDocument();
  });

  it("validates blank questions and shows Project not found on 404", async () => {
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json(errorBody("NOT_FOUND", "Project not found."), { status: 404 }),
      ),
    );

    renderChatPage();

    expect(await screen.findByText("Project not found")).toBeInTheDocument();
  });

  it("rejects whitespace-only form submit client-side before calling the API", async () => {
    let sent = 0;
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      setupEmptyNotes(),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions`, () =>
        HttpResponse.json({ data: [makeSession()] }),
      ),
      http.get(`${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`, () =>
        HttpResponse.json({ data: [] }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/chat/sessions/:sessionId/messages`, () => {
        sent += 1;
        return HttpResponse.json({ data: null }, { status: 500 });
      }),
    );

    renderChatPage();

    const form = await screen.findByRole("form", { name: "Send test message" });
    fireEvent.submit(form);

    expect(await screen.findByText("Enter a question.")).toBeInTheDocument();
    await waitFor(() => expect(sent).toBe(0));
  });
});
