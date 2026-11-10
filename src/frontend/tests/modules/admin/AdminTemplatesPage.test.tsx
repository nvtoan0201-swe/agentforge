import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { AdminTemplatesPage } from "@/modules/admin/pages/AdminTemplatesPage";
import type {
  AgentConfig,
  AgentTemplate,
  TemplateInput,
  TemplateUpdate,
} from "@/modules/admin/templatesApi";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

function makeConfig(overrides: Partial<AgentConfig> = {}): AgentConfig {
  return {
    schemaVersion: 1,
    name: "FAQ Assistant",
    description: "Answers frequently asked questions from uploaded documents.",
    instructions: "Answer customer questions concisely using only uploaded documents.",
    sampleAnswers: [],
    documentIds: [],
    handoffRules: [],
    apiActions: [],
    skills: [],
    ...overrides,
  };
}

const ACTIVE_TEMPLATE: AgentTemplate = {
  id: "33333333-3333-4333-8333-333333333301",
  name: "FAQ Assistant",
  description: "Answers frequently asked questions from uploaded documents.",
  config: makeConfig(),
  isActive: true,
  updatedAt: "2026-11-04T08:00:00Z",
};

const INACTIVE_TEMPLATE: AgentTemplate = {
  id: "33333333-3333-4333-8333-333333333302",
  name: "Email Triage",
  description: "Drafts polite replies for inbound support emails.",
  config: makeConfig({
    name: "Email Triage",
    description: "Drafts polite replies for inbound support emails.",
  }),
  isActive: false,
  updatedAt: "2026-10-29T08:00:00Z",
};

function renderTemplatesPage() {
  return renderAs("ADMIN", "/admin/templates", "/admin/templates", <AdminTemplatesPage />);
}

describe("AdminTemplatesPage", () => {
  it("requests includeInactive=true and renders active and inactive templates", async () => {
    const seenIncludeInactive: (string | null)[] = [];
    server.use(
      http.get(`${API}/api/v1/templates`, ({ request }) => {
        seenIncludeInactive.push(new URL(request.url).searchParams.get("includeInactive"));
        return HttpResponse.json({ data: [ACTIVE_TEMPLATE, INACTIVE_TEMPLATE] });
      }),
    );

    renderTemplatesPage();

    const activeCard = await screen.findByRole("article", { name: "FAQ Assistant" });
    const inactiveCard = screen.getByRole("article", { name: "Email Triage" });

    expect(seenIncludeInactive).toContain("true");
    expect(
      within(activeCard).getByRole("switch", { name: "Deactivate FAQ Assistant" }),
    ).toHaveAttribute("aria-checked", "true");
    expect(
      within(inactiveCard).getByRole("switch", { name: "Reactivate Email Triage" }),
    ).toHaveAttribute("aria-checked", "false");
    expect(within(inactiveCard).getByText("Off")).toBeInTheDocument();
  });

  it("creates a new template and edits an existing template", async () => {
    const user = userEvent.setup();
    let templates: AgentTemplate[] = [{ ...ACTIVE_TEMPLATE }];
    const createdPayloads: TemplateInput[] = [];
    const updatedPayloads: { id: string; body: TemplateUpdate }[] = [];

    server.use(
      http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: templates })),
      http.post(`${API}/api/v1/templates`, async ({ request }) => {
        const body = (await request.json()) as TemplateInput;
        createdPayloads.push(body);
        const created: AgentTemplate = {
          id: "33333333-3333-4333-8333-333333333309",
          name: body.name,
          description: body.description ?? "",
          config: body.config,
          isActive: true,
          updatedAt: "2026-11-09T10:00:00Z",
        };
        templates = [...templates, created];
        return HttpResponse.json({ data: created }, { status: 201 });
      }),
      http.patch(`${API}/api/v1/templates/:templateId`, async ({ params, request }) => {
        const templateId = String(params.templateId);
        const body = (await request.json()) as TemplateUpdate;
        updatedPayloads.push({ id: templateId, body });
        templates = templates.map((item) =>
          item.id === templateId
            ? {
                ...item,
                name: body.name ?? item.name,
                description: body.description ?? item.description,
                config: body.config ?? item.config,
                isActive: body.isActive ?? item.isActive,
              }
            : item,
        );
        const saved = templates.find((item) => item.id === templateId);
        if (!saved) throw new Error("template not found");
        return HttpResponse.json({ data: saved });
      }),
    );

    renderTemplatesPage();

    await screen.findByRole("article", { name: "FAQ Assistant" });
    await user.click(screen.getByRole("button", { name: /new template/i }));

    const createForm = await screen.findByRole("form", { name: "New template" });
    await user.type(within(createForm).getByLabelText(/^template name/i), "Order Tracker");
    await user.type(
      within(createForm).getByLabelText(/^description/i),
      "Looks up parcel delivery status.",
    );
    await user.type(
      within(createForm).getByLabelText(/^instructions/i),
      "Ask the customer for their order number first.",
    );
    await user.click(within(createForm).getByRole("button", { name: "Create template" }));

    await waitFor(() => expect(createdPayloads).toHaveLength(1));
    expect(createdPayloads[0]).toEqual({
      name: "Order Tracker",
      description: "Looks up parcel delivery status.",
      config: makeConfig({
        name: "Order Tracker",
        description: "Looks up parcel delivery status.",
        instructions: "Ask the customer for their order number first.",
      }),
    });
    expect(await screen.findByRole("article", { name: "Order Tracker" })).toBeInTheDocument();

    // Edit existing template
    const faqCard = screen.getByRole("article", { name: "FAQ Assistant" });
    await user.click(within(faqCard).getByRole("button", { name: "Edit" }));

    const editForm = await screen.findByRole("form", { name: "Edit template" });
    const descriptionField = within(editForm).getByLabelText(/^description/i);
    await user.clear(descriptionField);
    await user.type(descriptionField, "Updated starter FAQ template.");
    await user.click(within(editForm).getByRole("button", { name: "Save template" }));

    await waitFor(() => expect(updatedPayloads).toHaveLength(1));
    expect(updatedPayloads[0]?.id).toBe(ACTIVE_TEMPLATE.id);
    expect(updatedPayloads[0]?.body.description).toBe("Updated starter FAQ template.");
  });

  it("maps TEMPLATE_NAME_TAKEN to the name field and AGENT_CONFIG_INVALID details to their fields", async () => {
    const user = userEvent.setup();
    let mode: "name_taken" | "config_invalid" = "name_taken";

    server.use(
      http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: [ACTIVE_TEMPLATE] })),
      http.post(`${API}/api/v1/templates`, () => {
        if (mode === "name_taken") {
          return HttpResponse.json(
            errorBody("TEMPLATE_NAME_TAKEN", "A template with this name already exists."),
            { status: 409 },
          );
        }
        return HttpResponse.json(
          {
            error: {
              code: "AGENT_CONFIG_INVALID",
              message: "The agent configuration is not valid. Check the highlighted fields.",
              details: [
                {
                  field: "config.instructions",
                  issue: "instructions contain a disallowed placeholder",
                },
                {
                  field: "config.handoffRules[0].key",
                  issue: "handoff key is reserved",
                },
              ],
              traceId: "trace-cfg",
            },
          },
          { status: 400 },
        );
      }),
    );

    renderTemplatesPage();

    await screen.findByRole("article", { name: "FAQ Assistant" });
    await user.click(screen.getByRole("button", { name: /new template/i }));

    const form = await screen.findByRole("form", { name: "New template" });
    const nameInput = within(form).getByLabelText(/^template name/i);
    await user.type(nameInput, "FAQ Assistant");
    await user.click(within(form).getByRole("button", { name: "Create template" }));

    expect(
      await within(form).findByText("A template with this name already exists."),
    ).toBeInTheDocument();
    expect(nameInput).toHaveAttribute("aria-invalid", "true");

    // Now trigger AGENT_CONFIG_INVALID with details on config.instructions and config.handoffRules[0].key
    mode = "config_invalid";
    await user.clear(nameInput);
    await user.type(nameInput, "Clinic Booking");
    await user.click(within(form).getByRole("button", { name: /add handoff rule/i }));
    await user.type(within(form).getByLabelText("Handoff key 1"), "system");
    await user.type(within(form).getByLabelText("When 1"), "User asks for a doctor.");
    await user.type(within(form).getByLabelText("Message 1"), "A nurse will call you shortly.");
    await user.click(within(form).getByRole("button", { name: "Create template" }));

    expect(
      await within(form).findByText("instructions contain a disallowed placeholder"),
    ).toBeInTheDocument();
    expect(within(form).getByText("handoff key is reserved")).toBeInTheDocument();
    expect(within(form).getByLabelText(/^instructions/i)).toHaveAttribute("aria-invalid", "true");
    expect(within(form).getByLabelText("Handoff key 1")).toHaveAttribute("aria-invalid", "true");
  });

  it("deactivates an active template and reactivates an inactive template", async () => {
    const user = userEvent.setup();
    let templates: AgentTemplate[] = [{ ...ACTIVE_TEMPLATE }, { ...INACTIVE_TEMPLATE }];
    const patchCalls: { id: string; body: TemplateUpdate }[] = [];

    server.use(
      http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: templates })),
      http.patch(`${API}/api/v1/templates/:templateId`, async ({ params, request }) => {
        const templateId = String(params.templateId);
        const body = (await request.json()) as TemplateUpdate;
        patchCalls.push({ id: templateId, body });
        templates = templates.map((item) =>
          item.id === templateId ? { ...item, isActive: body.isActive ?? item.isActive } : item,
        );
        const updated = templates.find((item) => item.id === templateId);
        if (!updated) throw new Error("template not found");
        return HttpResponse.json({ data: updated });
      }),
    );

    renderTemplatesPage();

    const deactivateSwitch = await screen.findByRole("switch", {
      name: "Deactivate FAQ Assistant",
    });
    await user.click(deactivateSwitch);

    await waitFor(() =>
      expect(patchCalls).toContainEqual({ id: ACTIVE_TEMPLATE.id, body: { isActive: false } }),
    );
    expect(await screen.findByRole("switch", { name: "Reactivate FAQ Assistant" })).toHaveAttribute(
      "aria-checked",
      "false",
    );

    const reactivateSwitch = screen.getByRole("switch", { name: "Reactivate Email Triage" });
    await user.click(reactivateSwitch);

    await waitFor(() =>
      expect(patchCalls).toContainEqual({ id: INACTIVE_TEMPLATE.id, body: { isActive: true } }),
    );
    expect(await screen.findByRole("switch", { name: "Deactivate Email Triage" })).toHaveAttribute(
      "aria-checked",
      "true",
    );
  });

  it("renders empty and error states", async () => {
    server.use(http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: [] })));

    renderTemplatesPage();

    expect(await screen.findByText("No templates yet")).toBeInTheDocument();
  });

  it("shows an error state when templates fail to load", async () => {
    server.use(
      http.get(`${API}/api/v1/templates`, () =>
        HttpResponse.json(errorBody("INTERNAL_ERROR", "Service down."), { status: 500 }),
      ),
    );

    renderTemplatesPage();

    expect(await screen.findByText("We could not load templates")).toBeInTheDocument();
  });

  it("keeps the documentIds of the template and its skills when saving an edit", async () => {
    const user = userEvent.setup();
    const documentId = "44444444-4444-4444-8444-444444444401";
    const skillDocumentId = "44444444-4444-4444-8444-444444444402";
    const withDocuments: AgentTemplate = {
      ...ACTIVE_TEMPLATE,
      config: makeConfig({
        documentIds: [documentId],
        skills: [
          {
            key: "billing",
            name: "Billing questions",
            whenToUse: "The customer asks about an invoice.",
            instructions: "",
            documentIds: [skillDocumentId],
            apiActions: [],
          },
        ],
      }),
    };
    const updatedBodies: TemplateUpdate[] = [];
    server.use(
      http.get(`${API}/api/v1/templates`, () => HttpResponse.json({ data: [withDocuments] })),
      http.patch(`${API}/api/v1/templates/:templateId`, async ({ request }) => {
        updatedBodies.push((await request.json()) as TemplateUpdate);
        return HttpResponse.json({ data: withDocuments });
      }),
    );

    renderTemplatesPage();

    const card = await screen.findByRole("article", { name: "FAQ Assistant" });
    await user.click(within(card).getByRole("button", { name: "Edit" }));
    const form = await screen.findByRole("form", { name: "Edit template" });
    await user.click(within(form).getByRole("button", { name: "Save template" }));

    await waitFor(() => expect(updatedBodies).toHaveLength(1));
    expect(updatedBodies[0]?.config?.documentIds).toEqual([documentId]);
    expect(updatedBodies[0]?.config?.skills[0]?.documentIds).toEqual([skillDocumentId]);
  });
});
