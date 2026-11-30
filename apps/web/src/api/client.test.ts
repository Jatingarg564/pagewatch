import { afterEach, describe, expect, it, vi } from "vitest";

import { ApiError, apiRequest } from "./client";

function jsonResponse(status: number, body: unknown): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

/** Stub global fetch for one test and return the mock so calls can be inspected. */
function stubFetch(impl: () => Promise<Response>) {
  const mock = vi.fn(impl);
  vi.stubGlobal("fetch", mock);
  return mock;
}

/** Run a request that must fail and return the ApiError it threw. */
async function expectApiError(promise: Promise<unknown>): Promise<ApiError> {
  const error: unknown = await promise.catch((e: unknown) => e);
  expect(error).toBeInstanceOf(ApiError);
  return error as ApiError;
}

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("apiRequest", () => {
  it("returns the parsed body on success and sends cookies", async () => {
    const fetchMock = stubFetch(() => Promise.resolve(jsonResponse(200, { status: "ok" })));

    await expect(apiRequest("/api/v1/healthz")).resolves.toEqual({ status: "ok" });

    expect(fetchMock).toHaveBeenCalledOnce();
    const [path, init] = fetchMock.mock.calls[0] as unknown as [string, RequestInit];
    expect(path).toBe("/api/v1/healthz");
    expect(init.credentials).toBe("include");
  });

  it("turns the standard error body into an ApiError", async () => {
    stubFetch(() =>
      Promise.resolve(
        jsonResponse(503, {
          error: {
            code: "DATABASE_UNAVAILABLE",
            message: "The database is not reachable.",
            details: { retry: true },
          },
        }),
      ),
    );

    const error = await expectApiError(apiRequest("/api/v1/readyz"));
    expect(error.status).toBe(503);
    expect(error.code).toBe("DATABASE_UNAVAILABLE");
    expect(error.message).toBe("The database is not reachable.");
    expect(error.details).toEqual({ retry: true });
  });

  it("turns a network failure into a NETWORK_ERROR ApiError", async () => {
    stubFetch(() => Promise.reject(new TypeError("Failed to fetch")));

    const error = await expectApiError(apiRequest("/api/v1/healthz"));
    expect(error.status).toBe(0);
    expect(error.code).toBe("NETWORK_ERROR");
  });

  it("handles an error response that is not JSON (e.g. the dev proxy when the API is down)", async () => {
    stubFetch(() => Promise.resolve(new Response("<html>Bad Gateway</html>", { status: 502 })));

    const error = await expectApiError(apiRequest("/api/v1/healthz"));
    expect(error.status).toBe(502);
    expect(error.code).toBe("HTTP_502");
    expect(error.details).toEqual({});
  });
});
