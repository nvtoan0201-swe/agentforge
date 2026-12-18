import { onlineManager } from "@tanstack/react-query";
import { describe, expect, it, vi } from "vitest";

import { createQueryClient } from "@/app/query-client";
import { ApiError } from "@/shared/api/errors";
import { TOAST_ON_ERROR } from "@/shared/api/query-meta";
import { toast } from "@/shared/ui";

const failure = new ApiError(500, {
  code: "INTERNAL_ERROR",
  message: "Something went wrong.",
  details: [],
  traceId: "trace",
});

function failingQuery(meta?: typeof TOAST_ON_ERROR) {
  return { queryKey: ["failing", meta], queryFn: () => Promise.reject(failure), meta };
}

describe("createQueryClient", () => {
  it("shows a toast only for a query marked TOAST_ON_ERROR", async () => {
    const spy = vi.spyOn(toast, "error").mockImplementation(() => "");
    const client = createQueryClient();

    await client.fetchQuery(failingQuery(TOAST_ON_ERROR)).catch(() => undefined);

    expect(spy).toHaveBeenCalledWith("Something went wrong.");
    spy.mockRestore();
  });

  it("adds no toast when the screen shows the error, or for mutations", async () => {
    const spy = vi.spyOn(toast, "error").mockImplementation(() => "");
    const client = createQueryClient();

    await client.fetchQuery(failingQuery()).catch(() => undefined);
    await client
      .getMutationCache()
      .build(client, { mutationFn: () => Promise.reject(failure) })
      .execute(undefined)
      .catch(() => undefined);

    expect(spy).not.toHaveBeenCalled();
    spy.mockRestore();
  });

  it("fails a mutation at once while offline instead of pausing it", async () => {
    const client = createQueryClient();
    const offline = new TypeError("Failed to fetch");
    onlineManager.setOnline(false);

    try {
      const mutation = client
        .getMutationCache()
        .build(client, { mutationFn: () => Promise.reject(offline) });

      await expect(mutation.execute(undefined)).rejects.toBe(offline);
      expect(mutation.state.isPaused).toBe(false);
      expect(mutation.state.status).toBe("error");
    } finally {
      onlineManager.setOnline(true);
    }
  });
});
