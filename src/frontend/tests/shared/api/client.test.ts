import { http, HttpResponse } from "msw";
import { describe, expect, it } from "vitest";

import { api, unwrap } from "@/shared/api/client";
import { ApiError } from "@/shared/api/errors";
import { getSession, startSession } from "@/shared/auth/session";

import { errorBody, makeAuthResult } from "../../fixtures";
import { API, server } from "../../msw/server";

const me = makeAuthResult("unused").user;

/** /users/me answers TOKEN_EXPIRED unless the request carries `validToken`. */
function meHandler(validToken: string) {
  return http.get(`${API}/api/v1/users/me`, ({ request }) =>
    request.headers.get("Authorization") === `Bearer ${validToken}`
      ? HttpResponse.json({ data: me })
      : HttpResponse.json(errorBody("TOKEN_EXPIRED"), { status: 401 }),
  );
}

function refreshHandler(onCall: () => void, newToken = "new-token") {
  return http.post(`${API}/api/v1/auth/refresh`, () => {
    onCall();
    return HttpResponse.json({ data: makeAuthResult(newToken) });
  });
}

describe("api client", () => {
  it("sends the access token and unwraps data", async () => {
    startSession(makeAuthResult("good-token"));
    server.use(meHandler("good-token"));

    await expect(unwrap(api.GET("/api/v1/users/me"))).resolves.toEqual(me);
  });

  it("refreshes once on TOKEN_EXPIRED and repeats the request", async () => {
    startSession(makeAuthResult("old-token"));
    let refreshCalls = 0;
    server.use(
      meHandler("new-token"),
      refreshHandler(() => refreshCalls++),
    );

    const user = await unwrap(api.GET("/api/v1/users/me"));

    expect(user).toEqual(me);
    expect(refreshCalls).toBe(1);
    expect(getSession().accessToken).toBe("new-token");
  });

  it("shares one refresh between concurrent requests", async () => {
    startSession(makeAuthResult("old-token"));
    let refreshCalls = 0;
    server.use(
      meHandler("new-token"),
      refreshHandler(() => refreshCalls++),
    );

    await Promise.all([
      unwrap(api.GET("/api/v1/users/me")),
      unwrap(api.GET("/api/v1/users/me")),
      unwrap(api.GET("/api/v1/users/me")),
    ]);

    expect(refreshCalls).toBe(1);
  });

  it("ends the session and throws when the refresh fails", async () => {
    startSession(makeAuthResult("old-token"));
    server.use(
      meHandler("never-valid"),
      http.post(`${API}/api/v1/auth/refresh`, () =>
        HttpResponse.json(errorBody("AUTH_REFRESH_INVALID"), { status: 401 }),
      ),
    );

    const error = await unwrap(api.GET("/api/v1/users/me")).catch((e: unknown) => e);

    expect(error).toBeInstanceOf(ApiError);
    expect((error as ApiError).code).toBe("TOKEN_EXPIRED");
    expect(getSession().status).toBe("signedOut");
  });

  it("does not refresh more than once for one request", async () => {
    startSession(makeAuthResult("old-token"));
    let refreshCalls = 0;
    server.use(
      meHandler("never-valid"),
      refreshHandler(() => refreshCalls++),
    );

    await expect(unwrap(api.GET("/api/v1/users/me"))).rejects.toMatchObject({
      code: "TOKEN_EXPIRED",
    });
    expect(refreshCalls).toBe(1);
  });

  it("turns error bodies into ApiError with code, details and traceId", async () => {
    startSession(makeAuthResult("good-token"));
    server.use(
      http.patch(`${API}/api/v1/users/me`, () =>
        HttpResponse.json(
          {
            error: {
              code: "VALIDATION_FAILED",
              message: "Some fields are invalid.",
              details: [{ field: "displayName", issue: "too short" }],
              traceId: "abc123",
            },
          },
          { status: 400 },
        ),
      ),
    );

    const error = (await unwrap(
      api.PATCH("/api/v1/users/me", { body: { displayName: "x" } }),
    ).catch((e: unknown) => e)) as ApiError;

    expect(error.code).toBe("VALIDATION_FAILED");
    expect(error.status).toBe(400);
    expect(error.details).toEqual([{ field: "displayName", issue: "too short" }]);
    expect(error.traceId).toBe("abc123");
  });

  it("signs the user out on USER_BLOCKED", async () => {
    startSession(makeAuthResult("good-token"));
    server.use(
      http.get(`${API}/api/v1/users/me`, () =>
        HttpResponse.json(errorBody("USER_BLOCKED"), { status: 403 }),
      ),
    );

    await expect(unwrap(api.GET("/api/v1/users/me"))).rejects.toBeInstanceOf(ApiError);
    expect(getSession()).toMatchObject({ status: "signedOut", endedBy: "USER_BLOCKED" });
  });
});
