import { Link } from "react-router";

export function NotFoundPage() {
  return (
    <main className="mx-auto flex min-h-svh max-w-xl flex-col justify-center gap-4 px-6 py-16">
      <p className="font-mono text-sm text-muted">404</p>
      <h1 className="text-3xl font-semibold tracking-tight text-balance">Page not found</h1>
      <p className="text-muted">The page you are looking for does not exist or has moved.</p>
      <p>
        <Link to="/" className="font-medium text-accent underline underline-offset-4 hover:text-accent-hover">
          Go to the home page
        </Link>
      </p>
    </main>
  );
}
