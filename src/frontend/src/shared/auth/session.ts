import type { components } from "@/shared/api/schema";

export type SessionUser = components["schemas"]["Me"];
export type AuthResult = components["schemas"]["AuthResult"];
export type Role = components["schemas"]["UserRole"];

export type SessionStatus = "loading" | "signedIn" | "signedOut";

export interface Session {
  status: SessionStatus;
  user: SessionUser | null;
  /** Kept in memory only, never in localStorage (auth-and-permissions.md, Section 2.2). */
  accessToken: string | null;
  /** Error code that ended the session (for example USER_BLOCKED), if any. */
  endedBy: string | null;
}

const INITIAL_SESSION: Session = {
  status: "loading",
  user: null,
  accessToken: null,
  endedBy: null,
};

let session: Session = INITIAL_SESSION;
const listeners = new Set<() => void>();

function setSession(next: Session): void {
  session = next;
  listeners.forEach((listener) => listener());
}

export function getSession(): Session {
  return session;
}

export function subscribeToSession(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

export function startSession(result: AuthResult): void {
  setSession({
    status: "signedIn",
    user: result.user,
    accessToken: result.accessToken,
    endedBy: null,
  });
}

export function endSession(endedBy: string | null = null): void {
  setSession({ status: "signedOut", user: null, accessToken: null, endedBy });
}

/** Back to the initial state. Used by tests. */
export function resetSession(): void {
  setSession(INITIAL_SESSION);
}
