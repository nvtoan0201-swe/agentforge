// Typed `meta` of TanStack queries (api-conventions.md, Section 6).
import "@tanstack/react-query";

export interface AppQueryMeta extends Record<string, unknown> {
  /** True when the screen does not show the error itself, so a toast reports it. */
  errorToast?: boolean;
}

declare module "@tanstack/react-query" {
  interface Register {
    queryMeta: AppQueryMeta;
  }
}

/** For background queries whose screen has no place to show their error. */
export const TOAST_ON_ERROR: AppQueryMeta = { errorToast: true };
