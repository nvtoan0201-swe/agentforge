import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { ReportViolationPage } from "@/modules/admin/pages/ReportViolationPage";
import type { ReportProject, ViolationReport } from "@/modules/admin/reportsApi";

import { errorBody } from "../../fixtures";
import { API, server } from "../../msw/server";
import { renderAs } from "../../render";

const PROJECT_ID = "99999999-9999-4999-8999-999999999901";

function makeProject(overrides: Partial<ReportProject> = {}): ReportProject {
  return {
    id: PROJECT_ID,
    requestId: "88888888-8888-4888-8888-888888888801",
    title: "Lan's Bakery Order Bot",
    client: {
      id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
      displayName: "Test client",
      role: "CLIENT",
    },
    builder: {
      id: "77777777-7777-4777-8777-777777777701",
      displayName: "Thu Hà",
      role: "BUILDER",
    },
    status: "IN_PROGRESS",
    priceCents: 150000,
    revisionCount: 0,
    revisionsLeft: 2,
    latestVersionNo: 1,
    hasOpenReport: false,
    createdAt: "2026-11-01T08:00:00Z",
    approvedAt: null,
    cancelledAt: null,
    ...overrides,
  };
}

function makeReport(overrides: Partial<ViolationReport> = {}): ViolationReport {
  return {
    id: "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaa01",
    projectId: PROJECT_ID,
    projectTitle: "Lan's Bakery Order Bot",
    reporter: {
      id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
      displayName: "Test client",
      role: "CLIENT",
    },
    reason: "POOR_QUALITY",
    description: "The submitted bot ignores uploaded bakery recipes and invents prices.",
    status: "OPEN",
    resolution: null,
    resolutionNote: null,
    createdAt: "2026-11-08T09:00:00Z",
    resolvedAt: null,
    ...overrides,
  };
}

function renderReportPage(projectId = PROJECT_ID) {
  return renderAs(
    "CLIENT",
    "/projects/:id/report",
    `/projects/${projectId}/report`,
    <ReportViolationPage />,
  );
}

describe("ReportViolationPage", () => {
  it("validates reason and description length (20-2,000 characters) before sending", async () => {
    const user = userEvent.setup();
    const submitted: unknown[] = [];
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/reports`, async ({ request }) => {
        submitted.push(await request.json());
        return HttpResponse.json({ data: makeReport() }, { status: 201 });
      }),
    );

    renderReportPage();

    const submitButton = await screen.findByRole("button", { name: /send report/i });
    await user.click(submitButton);

    expect(await screen.findByText("Choose what happened.")).toBeInTheDocument();
    expect(
      screen.getByText("Write at least 20 characters explaining what happened."),
    ).toBeInTheDocument();
    expect(submitted).toHaveLength(0);

    await user.click(screen.getByRole("radio", { name: "Non-delivery" }));
    const description = screen.getByLabelText("Tell us more");
    await user.type(description, "a".repeat(19));
    await user.click(submitButton);

    expect(
      await screen.findByText("Write at least 20 characters explaining what happened."),
    ).toBeInTheDocument();
    expect(submitted).toHaveLength(0);

    await user.clear(description);
    await user.click(description);
    await user.paste("b".repeat(2001));
    await user.click(submitButton);

    expect(await screen.findByText("Use at most 2,000 characters.")).toBeInTheDocument();
    expect(submitted).toHaveLength(0);
  });

  it("submits a valid report and redirects to the project page", async () => {
    const user = userEvent.setup();
    const submitted: unknown[] = [];
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/reports`, async ({ request }) => {
        submitted.push(await request.json());
        return HttpResponse.json({ data: makeReport() }, { status: 201 });
      }),
    );

    const router = renderReportPage();

    await user.click(await screen.findByRole("radio", { name: "Poor quality" }));
    await user.type(
      screen.getByLabelText("Tell us more"),
      "The submitted bot ignores uploaded bakery recipes and invents prices.",
    );
    await user.click(screen.getByRole("button", { name: /send report/i }));

    await waitFor(() => expect(submitted).toHaveLength(1));
    expect(submitted[0]).toEqual({
      reason: "POOR_QUALITY",
      description: "The submitted bot ignores uploaded bakery recipes and invents prices.",
    });
    await waitFor(() => expect(router.state.location.pathname).toBe(`/projects/${PROJECT_ID}`));
    expect(
      await screen.findByText("Report submitted. An administrator will review it."),
    ).toBeInTheDocument();
  });

  it("displays 409 REPORT_ALREADY_OPEN and PROJECT_INVALID_STATE messages on the form", async () => {
    const user = userEvent.setup();
    let conflictCode = "REPORT_ALREADY_OPEN";
    let conflictMessage = "This project already has an open report under review.";

    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json({ data: makeProject() }),
      ),
      http.post(`${API}/api/v1/projects/:projectId/reports`, () =>
        HttpResponse.json(errorBody(conflictCode, conflictMessage), { status: 409 }),
      ),
    );

    const router = renderReportPage();

    await user.click(await screen.findByRole("radio", { name: "Non-delivery" }));
    await user.type(
      screen.getByLabelText("Tell us more"),
      "Builder has not delivered any working draft past the agreed deadline.",
    );
    await user.click(screen.getByRole("button", { name: /send report/i }));

    expect(
      await screen.findByText("This project already has an open report under review."),
    ).toBeInTheDocument();
    expect(router.state.location.pathname).toBe(`/projects/${PROJECT_ID}/report`);

    conflictCode = "PROJECT_INVALID_STATE";
    conflictMessage = "Reports can only be filed while a project is active or under review.";
    await user.click(screen.getByRole("button", { name: /send report/i }));

    expect(
      await screen.findByText(
        "Reports can only be filed while a project is active or under review.",
      ),
    ).toBeInTheDocument();
    expect(router.state.location.pathname).toBe(`/projects/${PROJECT_ID}/report`);
  });

  it("shows Project not found when the project returns 404", async () => {
    server.use(
      http.get(`${API}/api/v1/projects/:projectId`, () =>
        HttpResponse.json(errorBody("NOT_FOUND", "Project not found."), { status: 404 }),
      ),
    );

    renderReportPage();

    expect(await screen.findByText("Project not found")).toBeInTheDocument();
  });
});
