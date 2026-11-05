import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { createMemoryRouter, RouterProvider } from "react-router";
import { beforeAll, describe, expect, it } from "vitest";

import { buildRoutes } from "@/app/router";
import { AuthProvider } from "@/shared/auth/AuthProvider";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

function renderAppAt(initialEntry: string) {
  const router = createMemoryRouter(buildRoutes(), { initialEntries: [initialEntry] });
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  render(
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <RouterProvider router={router} />
      </AuthProvider>
    </QueryClientProvider>,
  );
  return { router };
}

function mockGuestBoot() {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json(errorBody("AUTH_REFRESH_INVALID", "Refresh token invalid."), {
        status: 401,
      }),
    ),
  );
}

describe("authentication pages and session lifecycle (TC-002-020, TC-002-021)", () => {
  beforeAll(() => {
    Element.prototype.scrollIntoView ??= () => undefined;
  });

  it("TC-002-020: renders documented sign-in error codes and never stores access tokens in web storage", async () => {
    const user = userEvent.setup();
    mockGuestBoot();

    const cases = [
      {
        code: "AUTH_INVALID_CREDENTIALS",
        status: 401,
        expected: "Invalid email or password.",
      },
      {
        code: "AUTH_ACCOUNT_LOCKED",
        status: 423,
        expected:
          "Too many failed sign-in attempts. Please wait 15 minutes or reset your password.",
      },
      {
        code: "USER_BLOCKED",
        status: 403,
        expected: "Your account has been blocked by an administrator.",
      },
      {
        code: "RATE_LIMITED",
        status: 429,
        expected: "Too many attempts. Please wait a minute and try again.",
      },
    ];

    renderAppAt("/sign-in");
    await screen.findByRole("heading", { level: 1, name: "Sign in" });

    await user.type(screen.getByLabelText("Email"), "client1@agentforge.test");
    await user.type(screen.getByLabelText("Password"), "Password123");

    for (const item of cases) {
      server.use(
        http.post(`${API}/api/v1/auth/login`, () =>
          HttpResponse.json(errorBody(item.code, item.expected), { status: item.status }),
        ),
      );
      await user.click(screen.getByRole("button", { name: "Sign in" }));
      expect(await screen.findByRole("alert")).toHaveTextContent(item.expected);
    }

    server.use(
      http.get(`${API}/api/v1/projects`, () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 20, totalItems: 0, totalPages: 0 },
        }),
      ),
    );
    // Now allow sign-in to succeed and confirm localStorage / sessionStorage stay completely empty.
    window.localStorage.clear();
    window.sessionStorage.clear();
    server.use(
      http.post(`${API}/api/v1/auth/login`, () =>
        HttpResponse.json({ data: makeAuthResult("secret-jwt-token", makeUser("CLIENT")) }),
      ),
    );
    await user.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByRole("heading", { level: 1, name: "Projects" })).toBeInTheDocument();
    expect(window.localStorage.length).toBe(0);
    expect(window.sessionStorage.length).toBe(0);
  });

  it("TC-002-020: surfaces AUTH_EMAIL_TAKEN on register and redirects new builders to /builder/profile", async () => {
    const user = userEvent.setup();
    mockGuestBoot();
    server.use(
      http.post(`${API}/api/v1/auth/register`, () =>
        HttpResponse.json(errorBody("AUTH_EMAIL_TAKEN", "Email already taken."), { status: 409 }),
      ),
      http.get(`${API}/api/v1/builders/:userId`, () =>
        HttpResponse.json(errorBody("NOT_FOUND", "Not found."), { status: 404 }),
      ),
    );

    const { router } = renderAppAt("/register");
    await screen.findByRole("heading", { level: 1, name: "Register" });

    // Switch Account role select from Client -> Builder via keyboard.
    const roleTrigger = screen.getByRole("combobox", { name: /Account role/i });
    roleTrigger.focus();
    await user.keyboard("{ArrowDown}{ArrowDown}{Enter}");

    await user.type(screen.getByLabelText("Display name"), "Phát Builder");
    await user.type(screen.getByLabelText("Email"), "builder@example.com");
    await user.type(screen.getByLabelText(/Password/), "Password123");

    await user.click(screen.getByRole("button", { name: "Create account" }));
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "An account with this email already exists.",
    );

    // Succeed as BUILDER -> must land on /builder/profile (002-accounts.md Section 2.4).
    const newBuilder = makeUser("BUILDER", { builderApprovalStatus: null });
    server.use(
      http.post(`${API}/api/v1/auth/register`, () =>
        HttpResponse.json(
          { data: makeAuthResult("builder-jwt-token", newBuilder) },
          { status: 201 },
        ),
      ),
    );

    await user.click(screen.getByRole("button", { name: "Create account" }));
    expect(
      await screen.findByRole("heading", { level: 1, name: "My builder profile" }),
    ).toBeInTheDocument();
    expect(router.state.location.pathname).toBe("/builder/profile");
    expect(window.localStorage.length).toBe(0);
  });

  it("TC-002-020: handles forgot-password confirmation and AUTH_RESET_TOKEN_INVALID on reset-password", async () => {
    const user = userEvent.setup();
    mockGuestBoot();
    server.use(
      http.post(
        `${API}/api/v1/auth/forgot-password`,
        () => new HttpResponse(null, { status: 204 }),
      ),
      http.post(`${API}/api/v1/auth/reset-password`, () =>
        HttpResponse.json(errorBody("AUTH_RESET_TOKEN_INVALID", "Token invalid."), { status: 400 }),
      ),
    );

    const { router } = renderAppAt("/forgot-password");
    await screen.findByRole("heading", { level: 1, name: "Forgot password" });

    await user.type(screen.getByLabelText("Email"), "unknown@example.com");
    await user.click(screen.getByRole("button", { name: "Send reset link" }));
    expect(await screen.findByText("Check for your reset link")).toBeInTheDocument();

    // Navigate to reset-password with an expired token -> shows AUTH_RESET_TOKEN_INVALID alert.
    await router.navigate("/reset-password?token=expired-token-123");
    await screen.findByRole("heading", { level: 1, name: "Reset password" });

    await user.type(screen.getByLabelText(/^New password/), "NewPassword123");
    await user.type(screen.getByLabelText("Confirm new password"), "NewPassword123");
    await user.click(screen.getByRole("button", { name: "Update password" }));

    expect(await screen.findByRole("alert")).toHaveTextContent(
      "This reset link is invalid or has expired.",
    );

    // Succeed on second attempt -> shows reset confirmation state.
    server.use(
      http.post(`${API}/api/v1/auth/reset-password`, () => new HttpResponse(null, { status: 204 })),
    );
    await user.click(screen.getByRole("button", { name: "Update password" }));
    expect(await screen.findByText("Your password has been reset")).toBeInTheDocument();
  });

  it("TC-002-021: refreshes once on reload and retries a TOKEN_EXPIRED protected call without redirecting", async () => {
    const clientUser = makeUser("CLIENT", { displayName: "Reloaded Client" });
    let refreshCalls = 0;
    let meCalls = 0;

    server.use(
      http.post(`${API}/api/v1/auth/refresh`, () => {
        refreshCalls += 1;
        return HttpResponse.json({
          data: makeAuthResult(`fresh-token-${refreshCalls}`, clientUser),
        });
      }),
      http.get(`${API}/api/v1/users/me`, ({ request }) => {
        meCalls += 1;
        // Simulate the initial boot token expiring right before /users/me is evaluated.
        if (meCalls === 1) {
          return HttpResponse.json(errorBody("TOKEN_EXPIRED", "Access token expired."), {
            status: 401,
          });
        }
        expect(request.headers.get("Authorization")).toBe("Bearer fresh-token-2");
        return HttpResponse.json({ data: clientUser });
      }),
    );

    const { router } = renderAppAt("/account");

    expect(
      await screen.findByRole("heading", { level: 1, name: "Account settings" }),
    ).toBeInTheDocument();
    await waitFor(() => {
      expect(meCalls).toBe(2);
    });
    expect(refreshCalls).toBe(2);
    expect(router.state.location.pathname).toBe("/account");
    expect(screen.getByDisplayValue("Reloaded Client")).toBeInTheDocument();
  });
});
