import createClient from "openapi-fetch";

import { apiBaseUrl } from "./client";
import { apiErrorFromResponse } from "./errors";
import type { paths } from "./schema";

/**
 * Credential-free fetch for /api/v1/public/* endpoints: never reads the signed-in session,
 * never sends cookies or Authorization headers, and never triggers a token refresh.
 */
export async function publicFetch(request: Request): Promise<Response> {
  const prepared = new Request(request, { credentials: "omit" });
  prepared.headers.delete("Authorization");
  const response = await fetch(prepared);
  if (!response.ok) {
    throw await apiErrorFromResponse(response);
  }
  return response;
}

export const publicApi = createClient<paths>({
  baseUrl: apiBaseUrl(),
  fetch: publicFetch,
});
