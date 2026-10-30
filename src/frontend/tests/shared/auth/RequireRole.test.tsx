import { render, screen } from "@testing-library/react";
import { http, HttpResponse } from "msw";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";

import { AuthProvider } from "@/shared/auth/AuthProvider";
import { RequireGuest, RequireRole } from "@/shared/auth/RequireRole";
import type { Role, SessionUser } from "@/shared/auth/session";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

function signedInAs(user: SessionUser) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("token", user) }),
    ),
  );
}

function signedOut() {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json(errorBody("AUTH_REFRESH_INVALID"), { status: 401 }),
    ),
  );
}

function renderGuarded(roles?: Role[], approvedBuilder = false) {
  const router = createMemoryRouter(
    [
      {
        path: "/secret",
        element: (
          <RequireRole roles={roles} approvedBuilder={approvedBuilder}>
            <p>Secret page</p>
          </RequireRole>
        ),
      },
      {
        path: "/sign-in",
        element: (
          <RequireGuest>
            <p>Sign-in page</p>
          </RequireGuest>
        ),
      },
      { path: "/projects", element: <p>Projects page</p> },
    ],
    { initialEntries: ["/secret"] },
  );
  render(
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>,
  );
}

describe("RequireRole", () => {
  it("shows the page to an allowed role", async () => {
    signedInAs(makeUser("CLIENT"));
    renderGuarded(["CLIENT"]);

    expect(await screen.findByText("Secret page")).toBeInTheDocument();
  });

  it("blocks a user with the wrong role", async () => {
    signedInAs(makeUser("BUILDER"));
    renderGuarded(["ADMIN"]);

    expect(await screen.findByText("You do not have access to this page")).toBeInTheDocument();
    expect(screen.queryByText("Secret page")).not.toBeInTheDocument();
  });

  it("sends a signed-out visitor to the sign-in page", async () => {
    signedOut();
    renderGuarded(["CLIENT"]);

    expect(await screen.findByText("Sign-in page")).toBeInTheDocument();
  });

  it("blocks a builder whose profile is not approved when approval is required", async () => {
    signedInAs(makeUser("BUILDER", { builderApprovalStatus: "PENDING" }));
    renderGuarded(["CLIENT", "BUILDER"], true);

    expect(await screen.findByText("Your builder profile is not approved yet")).toBeInTheDocument();
  });

  it("lets clients through when only builders need approval", async () => {
    signedInAs(makeUser("CLIENT"));
    renderGuarded(["CLIENT", "BUILDER"], true);

    expect(await screen.findByText("Secret page")).toBeInTheDocument();
  });

  it("allows any signed-in user when no role is given", async () => {
    signedInAs(makeUser("ADMIN"));
    renderGuarded();

    expect(await screen.findByText("Secret page")).toBeInTheDocument();
  });
});
