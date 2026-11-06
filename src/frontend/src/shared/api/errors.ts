import type { components } from "./schema";

type ErrorBody = components["schemas"]["ErrorResponse"]["error"];

export type ErrorDetail = ErrorBody["details"][number];

/** An error returned by the API in the format of api-conventions.md, Section 4. */
export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly details: ErrorDetail[];
  readonly traceId: string | null;

  constructor(status: number, body: ErrorBody) {
    super(body.message);
    this.name = "ApiError";
    this.code = body.code;
    this.status = status;
    this.details = body.details;
    this.traceId = body.traceId;
  }
}

export const NETWORK_ERROR_MESSAGE = "Could not reach the server. Please check your connection.";

/** Codes that end the session: the user is sent to the sign-in page (api-conventions.md, 6). */
export const SESSION_ENDING_CODES = new Set([
  "UNAUTHENTICATED",
  "AUTH_REFRESH_INVALID",
  "USER_BLOCKED",
]);

/** Codes that are shown somewhere other than a toast (api-conventions.md, Section 6). */
const CODES_WITHOUT_TOAST = new Set([
  "TOKEN_EXPIRED",
  "UNAUTHENTICATED",
  "AUTH_REFRESH_INVALID",
  "VALIDATION_FAILED",
  "NOT_FOUND",
]);

export function isApiError(error: unknown): error is ApiError {
  return error instanceof ApiError;
}

/** The trace ID users can quote for `error`, when the server sent one. */
export function traceIdOf(error: unknown): string | undefined {
  return isApiError(error) ? (error.traceId ?? undefined) : undefined;
}

/** Props of `ErrorState` (or a `List` error) for a failed load: the server message and trace ID. */
export function errorStateFor(title: string, error: unknown) {
  return {
    title,
    description: isApiError(error) ? error.message : NETWORK_ERROR_MESSAGE,
    traceId: traceIdOf(error),
  };
}

/** The message to show in a toast for `error`, or null when the error is shown elsewhere. */
export function toastMessageFor(error: unknown): string | null {
  if (!isApiError(error)) {
    return NETWORK_ERROR_MESSAGE;
  }
  return CODES_WITHOUT_TOAST.has(error.code) ? null : error.message;
}

/** Reads an error body; a body that is not in the agreed format becomes INTERNAL_ERROR. */
export async function apiErrorFromResponse(response: Response): Promise<ApiError> {
  try {
    const body = (await response.clone().json()) as { error?: ErrorBody };
    if (body.error?.code) {
      return new ApiError(response.status, body.error);
    }
  } catch {
    // Not JSON: fall through to the generic error below.
  }
  return new ApiError(response.status, {
    code: "INTERNAL_ERROR",
    message: "Something went wrong. Please try again.",
    details: [],
    traceId: response.headers.get("X-Trace-Id") ?? "",
  });
}
