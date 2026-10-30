import type { AuthResult, Role, SessionUser } from "@/shared/auth/session";

export function makeUser(role: Role, overrides: Partial<SessionUser> = {}): SessionUser {
  return {
    id: "3f6c1a9e-6c3b-4b8e-9a51-1f2d7a0c9b11",
    email: `${role.toLowerCase()}@agentforge.test`,
    displayName: `Test ${role.toLowerCase()}`,
    role,
    status: "ACTIVE",
    builderApprovalStatus: role === "BUILDER" ? "APPROVED" : null,
    createdAt: "2026-10-23T08:00:00Z",
    ...overrides,
  };
}

export function makeAuthResult(
  accessToken: string,
  user: SessionUser = makeUser("CLIENT"),
): AuthResult {
  return { accessToken, expiresIn: 900, user };
}

export function errorBody(code: string, message = "Error.") {
  return { error: { code, message, details: [], traceId: "trace-1" } };
}
