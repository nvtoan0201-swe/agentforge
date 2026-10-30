import createClient from "openapi-fetch";

import { endSession, getSession, startSession, type AuthResult } from "@/shared/auth/session";

import { ApiError, apiErrorFromResponse, SESSION_ENDING_CODES } from "./errors";
import type { components, paths } from "./schema";

export type PageMeta = components["schemas"]["PageMeta"];

const AUTH_PATH_PREFIX = "/api/v1/auth/";
const REFRESH_PATH = "/api/v1/auth/refresh";

export function apiBaseUrl(): string {
  return import.meta.env.VITE_API_BASE_URL ?? "";
}

let refreshInFlight: Promise<boolean> | null = null;

/**
 * Calls POST /auth/refresh with the refresh cookie and starts a new session.
 * Concurrent callers share one call. Resolves to false when the session cannot be refreshed.
 */
export function refreshSession(): Promise<boolean> {
  refreshInFlight ??= requestNewAccessToken().finally(() => {
    refreshInFlight = null;
  });
  return refreshInFlight;
}

async function requestNewAccessToken(): Promise<boolean> {
  const response = await fetch(`${apiBaseUrl()}${REFRESH_PATH}`, {
    method: "POST",
    credentials: "include",
  });
  if (!response.ok) {
    const error = await apiErrorFromResponse(response);
    endSession(error.code === "USER_BLOCKED" ? error.code : null);
    return false;
  }
  const body = (await response.json()) as { data: AuthResult };
  startSession(body.data);
  return true;
}

function prepareRequest(request: Request): Request {
  const isAuthEndpoint = new URL(request.url).pathname.startsWith(AUTH_PATH_PREFIX);
  const prepared = new Request(request, { credentials: isAuthEndpoint ? "include" : "omit" });
  const token = getSession().accessToken;
  if (token && !isAuthEndpoint) {
    prepared.headers.set("Authorization", `Bearer ${token}`);
  }
  return prepared;
}

/**
 * The fetch used by the generated client (frontend-architecture.md, Section 5): adds the access
 * token, sends cookies only to /auth/*, refreshes once on TOKEN_EXPIRED and repeats the request,
 * and turns every error body into an ApiError.
 */
export async function apiFetch(request: Request): Promise<Response> {
  const retryCopy = request.clone();
  let response = await fetch(prepareRequest(request));
  let error = response.ok ? null : await apiErrorFromResponse(response);
  if (error?.code === "TOKEN_EXPIRED" && (await refreshSession())) {
    response = await fetch(prepareRequest(retryCopy));
    error = response.ok ? null : await apiErrorFromResponse(response);
  }
  if (error) {
    if (SESSION_ENDING_CODES.has(error.code)) {
      endSession(error.code);
    }
    throw error;
  }
  return response;
}

export const api = createClient<paths>({ baseUrl: apiBaseUrl(), fetch: apiFetch });

/** Returns the `data` of a single-object response: `unwrap(api.GET("/api/v1/users/me"))`. */
export async function unwrap<T>(call: Promise<{ data?: { data: T } }>): Promise<T> {
  const { data } = await call;
  if (data === undefined) {
    throw emptyResponseError();
  }
  return data.data;
}

/** Returns `{ data, meta }` of a list response. */
export async function unwrapPage<T>(
  call: Promise<{ data?: { data: T[]; meta: PageMeta } }>,
): Promise<{ data: T[]; meta: PageMeta }> {
  const { data } = await call;
  if (data === undefined) {
    throw emptyResponseError();
  }
  return { data: data.data, meta: data.meta };
}

function emptyResponseError(): ApiError {
  return new ApiError(500, {
    code: "INTERNAL_ERROR",
    message: "The server returned an empty response.",
    details: [],
    traceId: "",
  });
}
