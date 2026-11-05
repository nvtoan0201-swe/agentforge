import type { ReactNode } from "react";
import { Link, Navigate, useLocation } from "react-router";

import { Button, EmptyState, Page, Spinner } from "@/shared/ui";

import { useAuth } from "./AuthProvider";
import type { Role, SessionUser } from "./session";

export const SIGN_IN_PATH = "/sign-in";

/** Where a signed-in user lands when they open a guest-only page such as /sign-in. */
export function homePathFor(role: Role): string {
  return role === "ADMIN" ? "/admin/builders" : "/projects";
}

export function isApprovedBuilder(user: SessionUser): boolean {
  return user.role === "BUILDER" && user.builderApprovalStatus === "APPROVED";
}

interface RequireRoleProps {
  /** Allowed roles; omit to allow every signed-in user. */
  roles?: Role[];
  /** When true, a builder must also have an approved profile. Other roles are not affected. */
  approvedBuilder?: boolean;
  children: ReactNode;
}

/**
 * Route guard by role and builder approval (frontend-architecture.md, Section 3). It only hides
 * pages; the backend always enforces the same rules.
 */
export function RequireRole({ roles, approvedBuilder = false, children }: RequireRoleProps) {
  const { status, user } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return <Spinner label="Loading" />;
  }
  if (status === "signedOut" || user === null) {
    return <Navigate to={SIGN_IN_PATH} replace state={{ from: location }} />;
  }
  if (roles && !roles.includes(user.role)) {
    return <AccessDenied />;
  }
  if (approvedBuilder && user.role === "BUILDER" && !isApprovedBuilder(user)) {
    return <BuilderNotApproved />;
  }
  return children;
}

interface RedirectLocationState {
  from?: { pathname?: string; search?: string };
}

/** Guest-only pages (sign in, register, password reset) send signed-in users to their home. */
export function RequireGuest({ children }: { children: ReactNode }) {
  const { status, user } = useAuth();
  const location = useLocation();

  if (status === "loading") {
    return <Spinner label="Loading" />;
  }
  if (user !== null) {
    const state = location.state as RedirectLocationState | null;
    const fromPath = state?.from?.pathname;
    const fromSearch = state?.from?.search ?? "";
    if (fromPath && fromPath !== SIGN_IN_PATH) {
      return <Navigate to={`${fromPath}${fromSearch}`} replace />;
    }
    if (
      location.pathname === "/register" &&
      user.role === "BUILDER" &&
      user.builderApprovalStatus === null
    ) {
      return <Navigate to="/builder/profile" replace />;
    }
    return <Navigate to={homePathFor(user.role)} replace />;
  }
  return children;
}

function AccessDenied() {
  return (
    <Page width="narrow">
      <EmptyState
        title="You do not have access to this page"
        action={
          <Button asChild variant="secondary">
            <Link to="/">Go to the home page</Link>
          </Button>
        }
      />
    </Page>
  );
}

function BuilderNotApproved() {
  return (
    <Page width="narrow">
      <EmptyState
        title="Your builder profile is not approved yet"
        description="An administrator reviews new builder profiles. You can still edit your profile."
        action={
          <Button asChild variant="secondary">
            <Link to="/builder/profile">Edit your profile</Link>
          </Button>
        }
      />
    </Page>
  );
}
