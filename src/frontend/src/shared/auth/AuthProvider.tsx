import { createContext, use, useEffect, useSyncExternalStore, type ReactNode } from "react";

import { api, refreshSession } from "@/shared/api/client";

import {
  endSession,
  getSession,
  startSession,
  subscribeToSession,
  type AuthResult,
  type Session,
} from "./session";

export interface Auth extends Session {
  /** Starts a session from the result of /auth/login or /auth/register. */
  signIn: (result: AuthResult) => void;
  /** Revokes the refresh token on the server and clears the session. */
  signOut: () => Promise<void>;
}

const AuthContext = createContext<Auth | null>(null);

async function signOut(): Promise<void> {
  try {
    await api.POST("/api/v1/auth/logout");
  } finally {
    endSession();
  }
}

/**
 * Holds the signed-in user and the access token in memory. On start it calls /auth/refresh, so a
 * page reload keeps the user signed in while the refresh cookie is valid.
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const session = useSyncExternalStore(subscribeToSession, getSession);

  useEffect(() => {
    if (getSession().status === "loading") {
      void refreshSession().catch(() => endSession());
    }
  }, []);

  return (
    <AuthContext value={{ ...session, signIn: startSession, signOut }}>{children}</AuthContext>
  );
}

export function useAuth(): Auth {
  const auth = use(AuthContext);
  if (auth === null) {
    throw new Error("useAuth must be used inside <AuthProvider>");
  }
  return auth;
}
