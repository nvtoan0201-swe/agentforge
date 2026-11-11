import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { ProjectDocumentsPage } from "@/modules/agents/pages/ProjectDocumentsPage";

import { API, server } from "../../msw/server";
import { makeDocument, PROJECT_ID, renderAs } from "./render";

const DOCUMENTS = `${API}/api/v1/projects/${PROJECT_ID}/documents`;

function renderPage() {
  return renderAs(
    "BUILDER",
    "/projects/:id/documents",
    `/projects/${PROJECT_ID}/documents`,
    <ProjectDocumentsPage />,
  );
}

describe("ProjectDocumentsPage", () => {
  it("uploads a file and polls until it is ready", async () => {
    const user = userEvent.setup();
    let stored = [] as ReturnType<typeof makeDocument>[];
    let uploads = 0;
    let contentType = "";
    server.use(
      http.get(DOCUMENTS, () => {
        const current = stored;
        // The second read after the upload reports the background task as finished.
        stored = stored.map((d) => ({ ...d, status: "READY" as const }));
        return HttpResponse.json({ data: current });
      }),
      http.post(DOCUMENTS, ({ request }) => {
        uploads += 1;
        contentType = request.headers.get("content-type") ?? "";
        const document = makeDocument({ fileName: "hours.txt", status: "PROCESSING" });
        stored = [document];
        return HttpResponse.json({ data: document }, { status: 201 });
      }),
    );
    renderPage();
    await screen.findByText("No documents yet. Upload the first one above.");

    const input = screen.getByLabelText("Upload documents");
    await user.upload(input, new File(["Open 8-17"], "hours.txt", { type: "text/plain" }));

    expect(await screen.findByText("Document uploaded")).toBeInTheDocument();
    expect(uploads).toBe(1);
    expect(contentType).toMatch(/^multipart\/form-data; boundary=/);
    const row = (
      await within(await screen.findByRole("list", { name: "Project documents" })).findByText(
        "hours.txt",
      )
    ).closest("li");
    if (!row) throw new Error("the file is not in the table");
    await waitFor(() => expect(within(row).getByText("Ready")).toBeInTheDocument(), {
      timeout: 5000,
    });
  }, 10_000);

  it("rejects unsupported files before sending and shows server errors", async () => {
    const user = userEvent.setup({ applyAccept: false });
    let uploads = 0;
    server.use(
      http.get(DOCUMENTS, () => HttpResponse.json({ data: [] })),
      http.post(DOCUMENTS, () => {
        uploads += 1;
        return HttpResponse.json(
          {
            error: {
              code: "AGENT_DOCUMENT_LIMIT",
              message: "The project already has 20 documents. Remove one before adding another.",
              details: [],
              traceId: "t",
            },
          },
          { status: 409 },
        );
      }),
    );
    renderPage();
    await screen.findByText("No documents yet. Upload the first one above.");

    await user.upload(screen.getByLabelText("Upload documents"), [
      new File(["x"], "virus.exe"),
      new File(["x"], "notes.md"),
    ]);

    expect(
      await screen.findByText("virus.exe: only PDF, DOCX, TXT and MD files are allowed."),
    ).toBeInTheDocument();
    expect(
      screen.getByText(
        "notes.md: The project already has 20 documents. Remove one before adding another.",
      ),
    ).toBeInTheDocument();
    expect(uploads).toBe(1);
  });

  it("removes a document after confirmation", async () => {
    const user = userEvent.setup();
    let documents = [makeDocument()];
    server.use(
      http.get(DOCUMENTS, () => HttpResponse.json({ data: documents })),
      http.delete(`${DOCUMENTS}/:documentId`, () => {
        documents = [];
        return new HttpResponse(null, { status: 204 });
      }),
      http.get(`${API}/api/v1/projects/${PROJECT_ID}/agent`, () => HttpResponse.json({ data: {} })),
    );
    renderPage();

    await user.click(await screen.findByRole("button", { name: "Remove price-list.pdf" }));
    await user.click(
      within(await screen.findByRole("alertdialog")).getByRole("button", {
        name: "Remove document",
      }),
    );

    expect(
      await screen.findByText("No documents yet. Upload the first one above."),
    ).toBeInTheDocument();
  });
});
