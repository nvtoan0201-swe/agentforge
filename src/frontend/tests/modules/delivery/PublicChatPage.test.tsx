import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { MemoryRouter, Route, Routes } from "react-router";
import { afterEach, describe, expect, it, vi } from "vitest";

import { PublicChatPage } from "@/modules/delivery/pages/PublicChatPage";
import { startSession } from "@/shared/auth/session";

import { errorBody, makeAuthResult } from "../../fixtures";
import { API, server } from "../../msw/server";

const PUBLIC_KEY = "agt_bakery_123";

function makeAgent(
  overrides: Partial<{
    name: string;
    description: string;
    welcomeMessage: string;
    available: boolean;
  }> = {},
) {
  return {
    name: "Lan's Bakery",
    description: "Usually replies instantly",
    welcomeMessage: "Hi! Ask me about cakes, hours or delivery.",
    available: true,
    ...overrides,
  };
}

function makeMessage(
  overrides: Partial<{
    id: string;
    role: "USER" | "AGENT";
    content: string;
    citations: Array<{ documentId: string; fileName: string; chunkIndex: number; excerpt: string }>;
    handoff: boolean;
    createdAt: string;
  }> = {},
) {
  return {
    id: "00000000-0000-0000-0000-000000000101",
    role: "AGENT" as const,
    content: "Yes, until 18:00 today. Want me to hold one?",
    citations: [],
    handoff: false,
    createdAt: "2026-11-26T10:00:00Z",
    ...overrides,
  };
}

function renderPublicChat(initialEntry = `/a/${PUBLIC_KEY}`) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter initialEntries={[initialEntry]}>
        <Routes>
          <Route path="/a/:publicKey" element={<PublicChatPage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  );
}

describe("PublicChatPage", () => {
  afterEach(() => {
    window.localStorage.clear();
  });

  it("renders the agent name and welcome message on load", async () => {
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
    );

    renderPublicChat();

    expect(
      await screen.findByRole("heading", { level: 1, name: "Lan's Bakery" }),
    ).toBeInTheDocument();
    expect(screen.getByText("Hi! Ask me about cakes, hours or delivery.")).toBeInTheDocument();
  });

  it("starts a LINK conversation on first question, stores id/token under publicKey, and shows citations and handoff", async () => {
    const startBodies: Array<Record<string, unknown>> = [];
    const receivedTokens: Array<string | null> = [];

    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, async ({ request }) => {
        startBodies.push((await request.json()) as Record<string, unknown>);
        return HttpResponse.json(
          {
            data: {
              conversationId: "conv-001",
              conversationToken: "vtok-secret-1",
              messageLimit: 50,
            },
          },
          { status: 201 },
        );
      }),
      http.post(
        `${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-001/messages`,
        async ({ request }) => {
          receivedTokens.push(request.headers.get("X-Conversation-Token"));
          return HttpResponse.json(
            {
              data: makeMessage({
                content: "Matcha cake is available until 18:00.",
                citations: [
                  {
                    documentId: "doc-1",
                    fileName: "menu.pdf",
                    chunkIndex: 0,
                    excerpt: "Matcha cake baked daily.",
                  },
                ],
                handoff: true,
              }),
            },
            { status: 201 },
          );
        },
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    const input = await screen.findByLabelText("Message");
    await user.type(input, "Is the matcha cake in stock?");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Matcha cake is available until 18:00.")).toBeInTheDocument();
    expect(screen.getByText("Source: menu.pdf")).toBeInTheDocument();
    expect(screen.getByText("Handed off to a person")).toBeInTheDocument();

    expect(startBodies).toEqual([{ channel: "LINK", parentOrigin: null }]);
    expect(receivedTokens).toEqual(["vtok-secret-1"]);

    const storedKey = Object.keys(window.localStorage).find((key) => key.includes(PUBLIC_KEY));
    expect(storedKey).toBeDefined();
    expect(window.localStorage.getItem(storedKey ?? "")).toBe(
      JSON.stringify({ conversationId: "conv-001", conversationToken: "vtok-secret-1" }),
    );
  });

  it("reloads history using X-Conversation-Token from localStorage", async () => {
    window.localStorage.setItem(
      `agentforge:public-chat:${PUBLIC_KEY}`,
      JSON.stringify({ conversationId: "conv-saved", conversationToken: "vtok-saved" }),
    );

    let tokenSent: string | null = null;
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.get(
        `${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-saved/messages`,
        ({ request }) => {
          tokenSent = request.headers.get("X-Conversation-Token");
          return HttpResponse.json({
            data: [
              makeMessage({ id: "m1", role: "USER", content: "Do you open on Sunday?" }),
              makeMessage({ id: "m2", role: "AGENT", content: "Yes, 08:00 to 18:00." }),
            ],
          });
        },
      ),
    );

    renderPublicChat();

    expect(await screen.findByText("Do you open on Sunday?")).toBeInTheDocument();
    expect(screen.getByText("Yes, 08:00 to 18:00.")).toBeInTheDocument();
    expect(tokenSent).toBe("vtok-saved");
  });

  it("shows only the neutral message when the agent is unavailable on load or returns DEPLOYMENT_UNAVAILABLE", async () => {
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent({ available: false }) }),
      ),
    );

    const view = renderPublicChat();
    expect(
      await screen.findByText("This assistant is temporarily unavailable."),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Message")).toBeDisabled();
    view.unmount();

    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent({ available: true }) }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, () =>
        HttpResponse.json(errorBody("DEPLOYMENT_UNAVAILABLE", "Deployment paused"), {
          status: 409,
        }),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    const input = await screen.findByLabelText("Message");
    await user.type(input, "Hello");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(
      await screen.findByText("This assistant is temporarily unavailable."),
    ).toBeInTheDocument();
    expect(screen.queryByText("Deployment paused")).not.toBeInTheDocument();
    expect(screen.getByLabelText("Message")).toBeDisabled();
  });

  it("offers a new conversation on CONVERSATION_MESSAGE_LIMIT", async () => {
    let conversationCount = 0;
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, () => {
        conversationCount += 1;
        return HttpResponse.json(
          {
            data: {
              conversationId: `conv-${conversationCount}`,
              conversationToken: `tok-${conversationCount}`,
              messageLimit: 50,
            },
          },
          { status: 201 },
        );
      }),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-1/messages`, () =>
        HttpResponse.json(errorBody("CONVERSATION_MESSAGE_LIMIT", "Limit reached"), {
          status: 409,
        }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-2/messages`, () =>
        HttpResponse.json({ data: makeMessage({ content: "Fresh reply!" }) }, { status: 201 }),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    await user.type(await screen.findByLabelText("Message"), "Question 50");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(
      await screen.findByText("This conversation reached the 50-message limit."),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Message")).toBeDisabled();

    await user.click(screen.getByRole("button", { name: "Start a new conversation" }));

    const input = screen.getByLabelText("Message");
    expect(input).toBeEnabled();
    expect(input).toHaveValue("Question 50");

    await user.click(screen.getByRole("button", { name: "Send" }));
    expect(await screen.findByText("Fresh reply!")).toBeInTheDocument();
    expect(conversationCount).toBe(2);
  });

  it("clears stale storage and starts a new conversation on CONVERSATION_NOT_FOUND", async () => {
    window.localStorage.setItem(
      `agentforge:public-chat:${PUBLIC_KEY}`,
      JSON.stringify({ conversationId: "conv-stale", conversationToken: "tok-stale" }),
    );

    let startCalls = 0;
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-stale/messages`, () =>
        HttpResponse.json(errorBody("CONVERSATION_NOT_FOUND", "Not found"), { status: 404 }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, () => {
        startCalls += 1;
        return HttpResponse.json(
          {
            data: {
              conversationId: "conv-fresh",
              conversationToken: "tok-fresh",
              messageLimit: 50,
            },
          },
          { status: 201 },
        );
      }),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-fresh/messages`, () =>
        HttpResponse.json({ data: makeMessage({ content: "Started cleanly." }) }, { status: 201 }),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    const input = await screen.findByLabelText("Message");
    await waitFor(() => {
      expect(window.localStorage.getItem(`agentforge:public-chat:${PUBLIC_KEY}`)).toBeNull();
    });

    await user.type(input, "Hello again");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Started cleanly.")).toBeInTheDocument();
    expect(startCalls).toBe(1);
    expect(window.localStorage.getItem(`agentforge:public-chat:${PUBLIC_KEY}`)).toBe(
      JSON.stringify({ conversationId: "conv-fresh", conversationToken: "tok-fresh" }),
    );
  });

  it("shows the not-found state on DEPLOYMENT_NOT_FOUND", async () => {
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json(errorBody("DEPLOYMENT_NOT_FOUND", "Not found"), { status: 404 }),
      ),
    );

    renderPublicChat();

    expect(
      await screen.findByRole("heading", { level: 1, name: "Assistant not found" }),
    ).toBeInTheDocument();
    expect(screen.queryByLabelText("Message")).not.toBeInTheDocument();
  });

  it("shows an origin error and disables input on DEPLOYMENT_ORIGIN_NOT_ALLOWED", async () => {
    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, () =>
        HttpResponse.json(
          errorBody("DEPLOYMENT_ORIGIN_NOT_ALLOWED", "Origin is not in allowlist."),
          { status: 403 },
        ),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat(`/a/${PUBLIC_KEY}?embed=1&origin=https%3A%2F%2Fother.example`);

    await user.type(await screen.findByLabelText("Message"), "Blocked?");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(
      await screen.findByText("This assistant cannot be used on this website."),
    ).toBeInTheDocument();
    expect(screen.getByLabelText("Message")).toBeDisabled();
  });

  it("never sends Authorization or cookies even when a user is signed in", async () => {
    startSession(makeAuthResult("client-secret-jwt"));
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const observedHeaders: Array<{ auth: string | null; cookie: string | null }> = [];
    let refreshCalled = false;

    server.use(
      http.post(`${API}/api/v1/auth/refresh`, () => {
        refreshCalled = true;
        return HttpResponse.json(errorBody("AUTH_REFRESH_INVALID"), { status: 401 });
      }),
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, ({ request }) => {
        observedHeaders.push({
          auth: request.headers.get("Authorization"),
          cookie: request.headers.get("Cookie"),
        });
        return HttpResponse.json({ data: makeAgent() });
      }),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, ({ request }) => {
        observedHeaders.push({
          auth: request.headers.get("Authorization"),
          cookie: request.headers.get("Cookie"),
        });
        return HttpResponse.json(
          {
            data: {
              conversationId: "conv-anon",
              conversationToken: "tok-anon",
              messageLimit: 50,
            },
          },
          { status: 201 },
        );
      }),
      http.post(
        `${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-anon/messages`,
        ({ request }) => {
          observedHeaders.push({
            auth: request.headers.get("Authorization"),
            cookie: request.headers.get("Cookie"),
          });
          return HttpResponse.json(
            { data: makeMessage({ content: "Anonymous ok" }) },
            { status: 201 },
          );
        },
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    await user.type(await screen.findByLabelText("Message"), "Hi");
    await user.click(screen.getByRole("button", { name: "Send" }));
    expect(await screen.findByText("Anonymous ok")).toBeInTheDocument();

    expect(refreshCalled).toBe(false);
    expect(observedHeaders).toHaveLength(3);
    for (const headers of observedHeaders) {
      expect(headers.auth).toBeNull();
      expect(headers.cookie).toBeNull();
    }

    const fetchCredentials = fetchSpy.mock.calls.map(
      ([input, init]) =>
        init?.credentials ?? (input instanceof Request ? input.credentials : undefined),
    );
    expect(fetchCredentials).toEqual(["omit", "omit", "omit"]);
  });

  it("hides the header in embed mode and starts a WIDGET conversation with parentOrigin", async () => {
    const startBodies: Array<Record<string, unknown>> = [];

    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, async ({ request }) => {
        startBodies.push((await request.json()) as Record<string, unknown>);
        return HttpResponse.json(
          {
            data: {
              conversationId: "conv-w1",
              conversationToken: "tok-w1",
              messageLimit: 50,
            },
          },
          { status: 201 },
        );
      }),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-w1/messages`, () =>
        HttpResponse.json({ data: makeMessage({ content: "Widget reply" }) }, { status: 201 }),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat(`/a/${PUBLIC_KEY}?embed=1&origin=https%3A%2F%2Fshop.example`);

    expect(
      await screen.findByText("Hi! Ask me about cakes, hours or delivery."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("banner")).not.toBeInTheDocument();
    expect(screen.queryByText("Lan's Bakery")).not.toBeInTheDocument();

    await user.type(screen.getByLabelText("Message"), "Widget hello");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Widget reply")).toBeInTheDocument();
    expect(startBodies).toEqual([{ channel: "WIDGET", parentOrigin: "https://shop.example" }]);
  });

  it("keeps working when localStorage throws in private windows", async () => {
    vi.spyOn(Storage.prototype, "getItem").mockImplementation(() => {
      throw new Error("SecurityError");
    });
    vi.spyOn(Storage.prototype, "setItem").mockImplementation(() => {
      throw new Error("SecurityError");
    });

    server.use(
      http.get(`${API}/api/v1/public/agents/${PUBLIC_KEY}`, () =>
        HttpResponse.json({ data: makeAgent() }),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations`, () =>
        HttpResponse.json(
          {
            data: {
              conversationId: "conv-priv",
              conversationToken: "tok-priv",
              messageLimit: 50,
            },
          },
          { status: 201 },
        ),
      ),
      http.post(`${API}/api/v1/public/agents/${PUBLIC_KEY}/conversations/conv-priv/messages`, () =>
        HttpResponse.json({ data: makeMessage({ content: "Works privately" }) }, { status: 201 }),
      ),
    );

    const user = userEvent.setup();
    renderPublicChat();

    await user.type(await screen.findByLabelText("Message"), "Private test");
    await user.click(screen.getByRole("button", { name: "Send" }));

    expect(await screen.findByText("Works privately")).toBeInTheDocument();
  });
});
