import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { AgentEditorPage } from "@/modules/agents/pages/AgentEditorPage";

import { API, server } from "../../msw/server";
import { makeConfig, makeDocument, makeWorkspace, PROJECT_ID, renderAs } from "./render";

const AGENT = `${API}/api/v1/projects/${PROJECT_ID}/agent`;

function useApi(workspace = makeWorkspace(), documents = [makeDocument()]) {
  server.use(
    http.get(AGENT, () => HttpResponse.json({ data: workspace })),
    http.get(`${API}/api/v1/projects/${PROJECT_ID}/documents`, () =>
      HttpResponse.json({ data: documents }),
    ),
    http.get(`${API}/api/v1/templates`, () =>
      HttpResponse.json({
        data: [
          {
            id: "33333333-3333-4333-8333-333333333333",
            name: "FAQ Assistant",
            description: "Answers frequently asked questions.",
            config: makeConfig({ name: "FAQ Assistant", instructions: "Answer FAQs." }),
            isActive: true,
            updatedAt: "2026-11-04T08:00:00Z",
          },
        ],
      }),
    ),
    http.get(`${API}/api/v1/skills`, () => HttpResponse.json({ data: [] })),
  );
}

function first(elements: HTMLElement[]): HTMLElement {
  const [element] = elements;
  if (!element) throw new Error("no element found");
  return element;
}

function cardOf(heading: HTMLElement): HTMLElement {
  const card = heading.closest<HTMLElement>(".rounded-lg");
  if (!card) throw new Error("the heading is not inside a card");
  return card;
}

function renderEditor(
  role: "BUILDER" | "CLIENT" = "BUILDER",
  path = `/projects/${PROJECT_ID}/agent`,
) {
  return renderAs(role, "/projects/:id/agent", path, <AgentEditorPage />);
}

describe("AgentEditorPage", () => {
  it("saves the draft with the edited configuration", async () => {
    const user = userEvent.setup();
    const saved: unknown[] = [];
    useApi();
    server.use(
      http.put(`${AGENT}/draft`, async ({ request }) => {
        const body = (await request.json()) as { config: ReturnType<typeof makeConfig> };
        saved.push(body);
        return HttpResponse.json({
          data: makeWorkspace({ draftConfig: body.config, updatedAt: "2026-11-04T09:00:00Z" }),
        });
      }),
    );
    renderEditor();

    const instructions = await screen.findByLabelText("Agent instructions");
    await user.clear(instructions);
    await user.type(instructions, "Answer in Vietnamese.");
    await user.click(screen.getByRole("checkbox", { name: "price-list.pdf" }));
    await user.click(screen.getByRole("button", { name: "Add handoff rule" }));
    await user.type(screen.getByLabelText("Key"), "refund");
    await user.type(screen.getByLabelText("When"), "The user asks for a refund.");
    await user.type(screen.getByLabelText("Message"), "A person will reply soon.");
    await user.click(first(screen.getAllByRole("button", { name: "Save draft" })));

    await waitFor(() => expect(saved).toHaveLength(1));
    expect(saved[0]).toEqual({
      config: makeConfig({
        instructions: "Answer in Vietnamese.",
        documentIds: [makeDocument().id],
        handoffRules: [
          {
            key: "refund",
            condition: "The user asks for a refund.",
            message: "A person will reply soon.",
          },
        ],
      }),
    });
    expect(await screen.findByText("Draft saved")).toBeInTheDocument();
  });

  it("shows AGENT_CONFIG_INVALID details under the field", async () => {
    const user = userEvent.setup();
    useApi(makeWorkspace({ draftConfig: makeConfig({ name: "Clinic" }) }));
    server.use(
      http.put(`${AGENT}/draft`, () =>
        HttpResponse.json(
          {
            error: {
              code: "AGENT_CONFIG_INVALID",
              message: "The agent configuration is not valid. Check the highlighted fields.",
              details: [{ field: "config.name", issue: "name is reserved" }],
              traceId: "trace-1",
            },
          },
          { status: 400 },
        ),
      ),
    );
    renderEditor();

    const name = await screen.findByLabelText("Name");
    await user.type(name, "!");
    await user.click(first(screen.getAllByRole("button", { name: "Save draft" })));

    expect(await screen.findByText("name is reserved")).toBeInTheDocument();
    expect(name).toHaveAttribute("aria-invalid", "true");
  });

  it("checks the mock response JSON before sending anything", async () => {
    const user = userEvent.setup();
    let calls = 0;
    useApi();
    server.use(
      http.put(`${AGENT}/draft`, () => {
        calls += 1;
        return HttpResponse.json({ data: makeWorkspace() });
      }),
    );
    renderEditor();

    await user.click(await screen.findByRole("button", { name: "Add API action" }));
    const action = within(cardOf(screen.getByRole("heading", { name: "Action 1" })));
    await user.type(action.getByLabelText("Key"), "check-slots");
    await user.type(action.getByLabelText("Name"), "Check slots");
    await user.type(action.getByLabelText("When to use"), "When asked for times.");
    await user.type(action.getByLabelText(/Mock response/), "{{not json");
    await user.click(first(screen.getAllByRole("button", { name: "Save draft" })));

    expect(await screen.findByText(/Enter valid JSON/)).toBeInTheDocument();
    expect(calls).toBe(0);
  });

  it("submits a new version after confirmation", async () => {
    const user = userEvent.setup();
    let submitted = false;
    useApi();
    server.use(
      http.post(`${AGENT}/submit`, () => {
        submitted = true;
        return HttpResponse.json(
          {
            data: {
              id: "44444444-4444-4444-8444-444444444444",
              projectId: PROJECT_ID,
              versionNo: 1,
              status: "SUBMITTED",
              submittedAt: "2026-11-04T09:00:00Z",
              config: makeConfig(),
            },
          },
          { status: 201 },
        );
      }),
    );
    renderEditor();

    await user.click(first(await screen.findAllByRole("button", { name: "Submit version" })));
    const dialog = await screen.findByRole("alertdialog");
    expect(within(dialog).getByText("Submit version 1?")).toBeInTheDocument();
    await user.click(within(dialog).getByRole("button", { name: "Submit version" }));

    await waitFor(() => expect(submitted).toBe(true));
    expect(await screen.findByText("Version 1 submitted")).toBeInTheDocument();
  });

  it("does not submit without instructions", async () => {
    const user = userEvent.setup();
    useApi(makeWorkspace({ draftConfig: makeConfig({ instructions: "" }), templateId: "t" }));
    renderEditor();

    await user.click(first(await screen.findAllByRole("button", { name: "Submit version" })));

    expect(
      await screen.findByText("Write the agent's instructions before submitting."),
    ).toBeInTheDocument();
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
  });

  it("starts a blank agent from a template", async () => {
    const user = userEvent.setup();
    const bodies: unknown[] = [];
    useApi(
      makeWorkspace({ draftConfig: makeConfig({ name: "Untitled agent", instructions: "" }) }),
    );
    server.use(
      http.put(`${AGENT}/draft`, async ({ request }) => {
        bodies.push(await request.json());
        return HttpResponse.json({
          data: makeWorkspace({
            templateId: "33333333-3333-4333-8333-333333333333",
            draftConfig: makeConfig({ name: "FAQ Assistant", instructions: "Answer FAQs." }),
            updatedAt: "2026-11-04T09:00:00Z",
          }),
        });
      }),
    );
    renderEditor();

    await user.click(await screen.findByRole("button", { name: "Use this template" }));

    await waitFor(() =>
      expect(bodies).toEqual([{ templateId: "33333333-3333-4333-8333-333333333333" }]),
    );
    expect(await screen.findByLabelText("Agent instructions")).toHaveValue("Answer FAQs.");
  });

  it("shows the client the submitted versions read-only", async () => {
    useApi(
      makeWorkspace({
        draftConfig: null,
        latestVersionNo: 1,
        versions: [{ versionNo: 1, status: "SUBMITTED", submittedAt: "2026-11-04T09:00:00Z" }],
      }),
    );
    server.use(
      http.get(`${AGENT}/versions/1`, () =>
        HttpResponse.json({
          data: {
            id: "44444444-4444-4444-8444-444444444444",
            projectId: PROJECT_ID,
            versionNo: 1,
            status: "SUBMITTED",
            submittedAt: "2026-11-04T09:00:00Z",
            config: makeConfig({ instructions: "Greet every patient." }),
          },
        }),
      ),
    );
    renderEditor("CLIENT");

    expect(await screen.findByRole("heading", { name: "Agent versions" })).toBeInTheDocument();
    expect(await screen.findByText("Greet every patient.")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Save draft" })).not.toBeInTheDocument();
  });

  it("shows not found for a project the user is not a member of", async () => {
    server.use(
      http.get(AGENT, () =>
        HttpResponse.json(
          {
            error: {
              code: "NOT_FOUND",
              message: "The item was not found.",
              details: [],
              traceId: "t",
            },
          },
          { status: 404 },
        ),
      ),
      http.get(`${API}/api/v1/projects/${PROJECT_ID}/documents`, () =>
        HttpResponse.json({ data: [] }),
      ),
    );
    renderEditor();

    expect(await screen.findByText("Project not found")).toBeInTheDocument();
  });
});
