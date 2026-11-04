import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { SkillLibraryPage } from "@/modules/agents/pages/SkillLibraryPage";

import { API, server } from "../../msw/server";
import { makeDocument, renderAs } from "./render";

const SKILL = {
  id: "55555555-5555-4555-8555-555555555555",
  name: "Billing questions",
  whenToUse: "Questions about prices.",
  skill: {
    key: "billing",
    name: "Billing questions",
    whenToUse: "Questions about prices.",
    instructions: "Quote prices in USD.",
    documentIds: [makeDocument().id],
    apiActions: [],
  },
  documents: [makeDocument()],
  createdAt: "2026-11-04T08:00:00Z",
};

function renderPage() {
  return renderAs("BUILDER", "/skills", "/skills", <SkillLibraryPage />);
}

describe("SkillLibraryPage", () => {
  it("lists saved skills and deletes one", async () => {
    const user = userEvent.setup();
    let skills = [SKILL];
    server.use(
      http.get(`${API}/api/v1/skills`, () => HttpResponse.json({ data: skills })),
      http.delete(`${API}/api/v1/skills/:skillId`, () => {
        skills = [];
        return new HttpResponse(null, { status: 204 });
      }),
    );
    renderPage();

    expect(await screen.findByText("Used for: Questions about prices.")).toBeInTheDocument();
    expect(screen.getByText("price-list.pdf")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Delete Billing questions" }));
    await user.click(
      within(await screen.findByRole("alertdialog")).getByRole("button", { name: "Delete skill" }),
    );

    expect(await screen.findByText("No saved skills yet")).toBeInTheDocument();
  });

  it("shows an error when the library cannot be loaded", async () => {
    server.use(
      http.get(`${API}/api/v1/skills`, () =>
        HttpResponse.json(
          { error: { code: "INTERNAL_ERROR", message: "Oops.", details: [], traceId: "t-9" } },
          { status: 500 },
        ),
      ),
    );
    renderPage();

    expect(await screen.findByText("We could not load your skills")).toBeInTheDocument();
    expect(screen.getByText("t-9")).toBeInTheDocument();
  });
});
