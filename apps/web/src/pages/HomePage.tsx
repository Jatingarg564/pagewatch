import { ApiError } from "../api/client";
import { useHealth } from "../hooks/useHealth";

export function HomePage() {
  return (
    <main className="mx-auto flex min-h-svh max-w-xl flex-col justify-center gap-8 px-6 py-16">
      <header className="flex flex-col gap-2">
        <h1 translate="no" className="text-4xl font-semibold tracking-tight">
          PageWatch
        </h1>
        <p className="text-lg text-pretty text-muted">
          Watch part of a webpage and get an alert when it changes.
        </p>
      </header>
      <ApiStatus />
    </main>
  );
}

function ApiStatus() {
  const { isPending, isError, error, refetch, isFetching } = useHealth();

  return (
    <section
      aria-labelledby="api-status-heading"
      className="rounded-lg border border-line bg-surface p-5"
    >
      <h2 id="api-status-heading" className="text-sm font-medium text-muted">
        API status
      </h2>
      {/* aria-live: screen readers announce when the status changes. */}
      <div aria-live="polite" className="mt-3">
        {isPending ? (
          <StatusLine tone="neutral" label="Checking the API…" />
        ) : isError ? (
          <div className="flex flex-col gap-3">
            <StatusLine tone="error" label="API is unreachable" />
            <p className="text-sm text-muted">{describeError(error)}</p>
            {error instanceof ApiError && (
              <p className="font-mono text-xs text-muted">Error code: {error.code}</p>
            )}
            <div>
              <button
                type="button"
                onClick={() => void refetch()}
                disabled={isFetching}
                className="min-h-11 rounded-md bg-accent px-4 text-sm font-medium text-white transition-colors hover:bg-accent-hover active:translate-y-px disabled:cursor-wait disabled:opacity-60"
              >
                {isFetching ? "Checking…" : "Retry"}
              </button>
            </div>
          </div>
        ) : (
          <StatusLine tone="ok" label="API is up" />
        )}
      </div>
    </section>
  );
}

function StatusLine({ tone, label }: { tone: "neutral" | "ok" | "error"; label: string }) {
  // motion-safe: the loading pulse stops for users who prefer reduced motion.
  const dot = { neutral: "bg-muted motion-safe:animate-pulse", ok: "bg-ok", error: "bg-error" }[
    tone
  ];
  return (
    <p className="flex items-center gap-2 font-medium">
      <span aria-hidden="true" className={`size-2.5 rounded-full ${dot}`} />
      {label}
    </p>
  );
}

function describeError(error: Error): string {
  const message = error instanceof ApiError ? error.message : "Something went wrong.";
  return `${message} Try again in a moment.`;
}
