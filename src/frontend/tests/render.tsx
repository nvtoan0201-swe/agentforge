import { QueryClientProvider } from "@tanstack/react-query";
import { render } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import type { ReactNode } from "react";
import { createMemoryRouter, RouterProvider } from "react-router";

import { createQueryClient } from "@/app/query-client";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { Role } from "@/shared/auth/session";
import { Toaster } from "@/shared/ui";

import { makeAuthResult, makeUser } from "./fixtures";
import { API, server } from "./msw/server";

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
  const queryClient = createQueryClient();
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
