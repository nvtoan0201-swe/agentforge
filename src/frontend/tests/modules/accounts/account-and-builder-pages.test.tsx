import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { http, HttpResponse } from "msw";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, expect, it } from "vitest";

import { buildRoutes } from "@/app/router";
import type { components } from "@/shared/api/schema";
import { AuthProvider } from "@/shared/auth/AuthProvider";
import type { SessionUser } from "@/shared/auth/session";

import { errorBody, makeAuthResult, makeUser } from "../../fixtures";
import { API, server } from "../../msw/server";

type BuilderProfileRecord = components["schemas"]["BuilderProfile"];
type ReviewRecord = components["schemas"]["Review"];

function renderSignedIn(path: string, user: SessionUser) {
  server.use(
    http.post(`${API}/api/v1/auth/refresh`, () =>
      HttpResponse.json({ data: makeAuthResult("active-token", user) }),
    ),
  );
  const router = createMemoryRouter(buildRoutes(), { initialEntries: [path] });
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

describe("AccountPage, BuilderProfileEditPage, and BuilderProfilePage", () => {
  it("updates display name and validates wrong current password on /account", async () => {
    const user = userEvent.setup();
    const initialUser = makeUser("CLIENT", { displayName: "Initial Name" });

    server.use(
      http.get(`${API}/api/v1/users/me`, () => HttpResponse.json({ data: initialUser })),
      http.patch(`${API}/api/v1/users/me`, async ({ request }) => {
        const body = (await request.json()) as {
          displayName?: string;
          currentPassword?: string;
        };
        if (body.currentPassword === "WrongPass1") {
          return HttpResponse.json(
            errorBody("AUTH_INVALID_CREDENTIALS", "The current password is incorrect."),
            { status: 401 },
          );
        }
        return HttpResponse.json({
          data: { ...initialUser, displayName: body.displayName ?? initialUser.displayName },
        });
      }),
    );

    renderSignedIn("/account", initialUser);
    await screen.findByRole("heading", { level: 1, name: "Account settings" });

    const nameField = screen.getByLabelText("Display name");
    await user.clear(nameField);
    await user.type(nameField, "Linh Nguyen");
    await user.click(screen.getByRole("button", { name: "Save display name" }));

    // Header user indicator in AppLayout updates immediately!
    expect(
      await screen.findByRole("button", { name: "Account menu for Linh Nguyen" }),
    ).toBeInTheDocument();

    const passwordForm = screen.getByRole("form", { name: "Change password" });
    await user.type(within(passwordForm).getByLabelText("Current password"), "WrongPass1");
    await user.type(within(passwordForm).getByLabelText(/New password/), "NewPassword123");
    await user.click(within(passwordForm).getByRole("button", { name: "Change password" }));

    expect(await screen.findByText("The current password is incorrect.")).toBeInTheDocument();
  });

  it("creates a new builder profile with skills and portfolio items on /builder/profile", async () => {
    const user = userEvent.setup();
    const builderUser = makeUser("BUILDER", { builderApprovalStatus: null });
    let savedPayload: unknown = null;

    server.use(
      http.get(`${API}/api/v1/builders/:userId`, () =>
        HttpResponse.json(errorBody("NOT_FOUND", "Not found."), { status: 404 }),
      ),
      http.put(`${API}/api/v1/builders/me/profile`, async ({ request }) => {
        const body = (await request.json()) as components["schemas"]["BuilderProfileInput"];
        savedPayload = body;
        const responseProfile: BuilderProfileRecord = {
          user: {
            id: builderUser.id,
            displayName: builderUser.displayName,
            role: "BUILDER",
          },
          headline: body.headline,
          bio: body.bio ?? null,
          skills: body.skills,
          portfolio: body.portfolio,
          approvalStatus: "PENDING",
          ratingAvg: 0,
          ratingCount: 0,
          updatedAt: "2026-11-05T00:00:00Z",
        };
        return HttpResponse.json({ data: responseProfile });
      }),
    );

    renderSignedIn("/builder/profile", builderUser);
    await screen.findByRole("heading", { level: 1, name: "My builder profile" });
    expect(await screen.findByText("Complete your builder profile")).toBeInTheDocument();

    await user.type(screen.getByLabelText("Headline"), "Grounded Support Agent Specialist");
    await user.type(screen.getByLabelText(/^Bio/), "Builds verifiable RAG agents.");

    const skillsInput = screen.getByLabelText("Skill tags");
    await user.type(skillsInput, "RAG{Enter}Shopify API{Enter}");

    await user.click(screen.getByRole("button", { name: "Add portfolio item" }));
    await user.type(screen.getByLabelText("Project title"), "Order Status Bot");
    await user.type(
      screen.getByLabelText(/^Description/),
      "Answers order tracking and refund questions.",
    );
    await user.type(screen.getByLabelText(/^Project URL/), "https://example.com/order-bot");

    await user.click(screen.getByRole("button", { name: "Submit profile" }));

    expect(await screen.findByText("Awaiting administrator review")).toBeInTheDocument();
    expect(savedPayload).toEqual({
      headline: "Grounded Support Agent Specialist",
      bio: "Builds verifiable RAG agents.",
      skills: ["RAG", "Shopify API"],
      portfolio: [
        {
          title: "Order Status Bot",
          description: "Answers order tracking and refund questions.",
          url: "https://example.com/order-bot",
        },
      ],
    });
  });

  it("renders builder profile rating, portfolio, and empty/populated review states on /builders/:userId", async () => {
    const clientViewer = makeUser("CLIENT");
    const targetId = "22222222-2222-4222-8222-222222222222";
    const approvedProfile: BuilderProfileRecord = {
      user: { id: targetId, displayName: "Minh Hoang", role: "BUILDER" },
      headline: "Clinic & Helpdesk AI Builder",
      bio: "Delivered 15 grounded customer support assistants.",
      skills: ["RAG", "Human Handoff"],
      portfolio: [
        {
          title: "Dental Booking Agent",
          description: "Handles intake and emergency escalation.",
          url: "https://example.com/dental",
        },
      ],
      approvalStatus: "APPROVED",
      ratingAvg: 4.8,
      ratingCount: 2,
      updatedAt: "2026-11-04T10:00:00Z",
    };

    const sampleReviews: ReviewRecord[] = [
      {
        id: "33333333-3333-4333-8333-333333333333",
        projectId: "44444444-4444-4444-8444-444444444444",
        reviewer: {
          id: clientViewer.id,
          displayName: "Linh Tran",
          role: "CLIENT",
        },
        reviewee: approvedProfile.user,
        rating: 5,
        comment: "Fast delivery and accurate citations on every test question.",
        createdAt: "2026-11-04T12:00:00Z",
      },
    ];

    server.use(
      http.get(`${API}/api/v1/builders/${targetId}`, () =>
        HttpResponse.json({ data: approvedProfile }),
      ),
      http.get(`${API}/api/v1/users/${targetId}/reviews`, () =>
        HttpResponse.json({
          data: sampleReviews,
          meta: { page: 1, pageSize: 10, totalItems: 1, totalPages: 1 },
        }),
      ),
    );

    const { router } = renderSignedIn(`/builders/${targetId}`, clientViewer);
    expect(
      await screen.findByRole("heading", { level: 1, name: "Minh Hoang" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("img", { name: "4.8 out of 5, 2 reviews" })).toBeInTheDocument();
    expect(screen.getByText("Human Handoff")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /Visit project/i })).toHaveAttribute(
      "href",
      "https://example.com/dental",
    );
    expect(
      await screen.findByText("Fast delivery and accurate citations on every test question."),
    ).toBeInTheDocument();

    // Navigate to a builder with zero reviews -> shows EmptyState ("No reviews yet").
    const zeroReviewId = "55555555-5555-4555-8555-555555555555";
    server.use(
      http.get(`${API}/api/v1/builders/${zeroReviewId}`, () =>
        HttpResponse.json({
          data: {
            ...approvedProfile,
            user: { id: zeroReviewId, displayName: "New Approved Builder", role: "BUILDER" },
            ratingAvg: 0,
            ratingCount: 0,
          },
        }),
      ),
      http.get(`${API}/api/v1/users/${zeroReviewId}/reviews`, () =>
        HttpResponse.json({
          data: [],
          meta: { page: 1, pageSize: 10, totalItems: 0, totalPages: 0 },
        }),
      ),
    );

    await router.navigate(`/builders/${zeroReviewId}`);
    expect(
      await screen.findByRole("heading", { level: 1, name: "New Approved Builder" }),
    ).toBeInTheDocument();
    expect(await screen.findByRole("heading", { name: "No reviews yet" })).toBeInTheDocument();
  });
});
