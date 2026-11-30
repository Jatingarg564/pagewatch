// Shapes of API responses. Keep these in sync with the backend (apps/api).

/** Standard error body for every API error (design doc §9.1). */
export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
    details: Record<string, unknown>;
  };
}

/** GET /api/v1/healthz */
export interface HealthResponse {
  status: "ok";
}
