import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import type { ReactNode } from "react";
import { createMemoryRouter, RouterProvider } from "react-router";

import type { components } from "@/shared/api/schema";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";
import { Toaster } from "@/shared/ui";

import { makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

export const PROJECT_ID = "11111111-1111-4111-8111-111111111111";

/** Renders `element` at `path` (matched by `pattern`) for a signed-in user of `role`. */
export function renderAs(role: Role, pattern: string, path: string, element: ReactNode) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", makeUser(role)) }),
    ),
  );
  const router = createMemoryRouter(
    [
      { path: pattern, element },
      { path: "*", element: <p>Other page</p> },
    ],
    { initialEntries: [path] },
  );
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
        <Toaster />
      </AuthProvider>
    </QueryClientProvider>,
  );
  return router;
}

export function makeConfig(
  overrides: Partial<components["schemas"]["AgentConfig"]> = {},
): components["schemas"]["AgentConfig"] {
  return {
    schemaVersion: 1,
    name: "Clinic assistant",
    description: "",
    instructions: "Be polite.",
    sampleAnswers: [],
    documentIds: [],
    handoffRules: [],
    apiActions: [],
    skills: [],
    ...overrides,
  };
}

export function makeWorkspace(
  overrides: Partial<components["schemas"]["AgentWorkspace"]> = {},
): components["schemas"]["AgentWorkspace"] {
  return {
    projectId: PROJECT_ID,
    templateId: null,
    draftConfig: makeConfig(),
    latestVersionNo: 0,
    versions: [],
    updatedAt: "2026-11-04T08:00:00Z",
    ...overrides,
  };
}

export function makeDocument(
  overrides: Partial<components["schemas"]["Document"]> = {},
): components["schemas"]["Document"] {
  return {
    id: "22222222-2222-4222-8222-222222222222",
    fileName: "price-list.pdf",
    contentType: "application/pdf",
    sizeBytes: 2048,
    status: "READY",
    uploadedBy: {
      id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
      displayName: "Test builder",
      role: "BUILDER",
    },
    createdAt: "2026-11-04T08:00:00Z",
    ...overrides,
  };
}
