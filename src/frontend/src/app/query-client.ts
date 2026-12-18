import { type Query, QueryCache, QueryClient } from "@tanstack/react-query";

import { toastMessageFor } from "@/shared/api/errors";
import { toast } from "@/shared/ui";

/** Default error behaviour of api-conventions.md, Section 6: screens show their own errors; only a
 * query marked `TOAST_ON_ERROR` (its screen has no place for the error) becomes a toast. */
function showErrorToast(error: unknown, query: Query<unknown, unknown, unknown>): void {
  const message = query.meta?.errorToast ? toastMessageFor(error) : null;
  if (message) {
    toast.error(message);
  }
}

/** Mutations use `networkMode: "always"`: offline, the request fails at once and the screen shows
 * its error with Try again, instead of the default `"online"` that pauses it with no message. */
export function createQueryClient(): QueryClient {
  return new QueryClient({
    queryCache: new QueryCache({ onError: showErrorToast }),
    defaultOptions: { queries: { retry: false }, mutations: { networkMode: "always" } },
  });
}
