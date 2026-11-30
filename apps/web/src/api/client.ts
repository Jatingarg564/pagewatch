import type { ApiErrorBody } from "./types";

/** Any failed API call. `status` is 0 when the request never got a response. */
export class ApiError extends Error {
  readonly status: number;
  readonly code: string;
  readonly details: Record<string, unknown>;

  constructor(status: number, code: string, message: string, details: Record<string, unknown> = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
    this.details = details;
  }
}

/**
 * Call the API on our own origin. `path` always starts with /api/v1 — never a host
 * (the dev proxy and the Vercel rewrite forward it). Returns the parsed JSON body;
 * throws ApiError on any failure.
 */
export async function apiRequest<T>(path: string, init: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    // "include" sends the session cookie (needed once auth exists).
    response = await fetch(path, { ...init, credentials: "include" });
  } catch {
    // fetch only rejects when no response arrived: offline, DNS, connection refused.
    throw new ApiError(0, "NETWORK_ERROR", "Could not reach the server. Check your connection.");
  }

  // The caller states the type T; the body is not validated at runtime.
  const body: unknown = await response.json().catch(() => null);
  if (response.ok) {
    return body as T;
  }
  if (isApiErrorBody(body)) {
    const { code, message, details } = body.error;
    throw new ApiError(response.status, code, message, details);
  }
  // Not our error format, e.g. the Vite proxy's own error page when the API is down.
  throw new ApiError(
    response.status,
    `HTTP_${String(response.status)}`,
    `The server responded with an error (HTTP ${String(response.status)}).`,
  );
}

function isApiErrorBody(body: unknown): body is ApiErrorBody {
  if (typeof body !== "object" || body === null || !("error" in body)) return false;
  const error: unknown = body.error;
  return (
    typeof error === "object" &&
    error !== null &&
    "code" in error &&
    typeof error.code === "string" &&
    "message" in error &&
    typeof error.message === "string"
  );
}
