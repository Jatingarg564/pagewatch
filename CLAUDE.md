# CLAUDE.md — PageWatch

## What this project is
PageWatch lets a signed-in user watch a specific part of a webpage (URL + optional CSS selector)
and get a Telegram or email alert with a diff when that part changes. It is a solo portfolio
project: the owner must be able to explain every line in an interview.

The full design is in `docs/PageWatch_Design_Document.pdf` (local only, git-ignored).
Read the relevant section before starting a task. Section numbers below refer to that document.

## Stack (do not change without asking)
- Frontend: React + TypeScript + Vite, React Router, TanStack Query, react-hook-form + zod, Tailwind. Hosted on Vercel.
- Backend: Python 3.14, FastAPI, SQLAlchemy 2.x (async) + asyncpg, Alembic, Pydantic v2, pydantic-settings.
- Database: PostgreSQL. It is also the job queue (`FOR UPDATE SKIP LOCKED`). No Redis, no Celery.
- Engine: httpx, selectolax, difflib, google-re2. Passwords: argon2-cffi.
- Tests: pytest, pytest-asyncio, respx, Vitest, Playwright. Quality: ruff, mypy (strict), ESLint, tsc.
- Python tooling: uv (`pyproject.toml` + `uv.lock`). Node tooling: npm, Node 26.
- Local dev: native PostgreSQL 18 on Windows (no Docker for now). CI: GitHub Actions. API + worker on Render/Railway.
- Repo: monorepo (frontend, backend, worker and fixture site in one repository).

## Repository layout
```
apps/api/            FastAPI app, worker, engine, alembic, tests
apps/web/            React SPA
apps/fixture-site/   tiny test website whose content tests can change
docs/                design doc (git-ignored); docs/adr/ is tracked
```
Backend module layout is in design doc §6.1–6.2. Keep the `engine/` package pure: no database access.

## Environment and commands
- Dev machine: Windows, PowerShell. Give PowerShell commands, not bash.
- Local Postgres: Windows PostgreSQL 18 at `localhost:5432`, user `pagewatcher`,
  databases `pagewatch` (dev) and `pagewatch_test` (tests only).
- Settings come from `.env` at the repo root (`DATABASE_URL`, `TEST_DATABASE_URL`, `PSQL_PATH`, ...).
  `.env.example` lists every variable with placeholders.

Backend (run from `apps/api`):
- First time: `uv sync`
- Run API: `uv run uvicorn app.main:create_app --factory --reload` (docs at http://127.0.0.1:8000/api/docs)
- Tests: `uv run pytest`
- Lint / format / types: `uv run ruff check .` ; `uv run ruff format --check .` ; `uv run mypy app tests`
- Auto-fix: `uv run ruff check --fix .` ; `uv run ruff format .`
- DB shell: `uv run dbshell` (set `PSQL_PATH` in `.env` if psql is not on PATH)
- New migration / apply migrations: `TBD` (Alembic not added yet)

Frontend (run from `apps/web`):
- First time: `npm install`
- Dev server: `npm run dev` (http://localhost:5173; `/api` is proxied to the API on port 8000)
- Lint / types / tests: `npm run lint` ; `npm run typecheck` ; `npm test`
- Production build / preview: `npm run build` ; `npm run preview`

## How to work with me (the owner)
1. **Plan first.** For every task, explain the approach, files to touch, and tests to write. Wait for my approval before writing code.
2. **One module or endpoint per task.** Never build a whole phase in one go.
3. **Tests first** for engine, worker and API logic. Use test case IDs from design doc §13.2 (e.g. `SEC-01`) in test names or docstrings.
4. **Explain non-obvious code** in a short comment or in your reply. Prefer simple, readable code over clever code.
5. **Ask before** adding a dependency, changing the stack, changing the database schema beyond the task, or making any product decision listed in design doc §16.
6. When done, tell me: what changed, how to run it, how to test it by hand, and anything I should review closely.
7. **Check current docs, not memory,** for package versions and configuration syntax.
8. **At the end of every task, update "Current status" below** (I review it before committing).

## Skills to use
In every plan, say which of these skills you will use for the task.
- **All code changes:** `andrej-karpathy-skills:karpathy-guidelines` — keep changes simple, minimal and focused.
- **UI work** (pages, components, layout, styling): `taste-skill:design-taste-frontend` while building,
  then review with `web-design-guidelines` (including accessibility).
- **Browser checks and end-to-end tests:** `playwright-cli`. Ask me to start the API/web servers first if needed.
- **Turning a mockup or screenshot into UI:** `image-to-code` (only when I provide an image).
- **Claude Code automation suggestions** (hooks, etc.): `claude-code-setup:claude-automation-recommender`, only when I ask.
- **Reading the design PDF:** use `pdf` only if reading it directly fails.
- Do not use document/office skills (docs, docx, pptx, xlsx, google-workspace, morning) for this project.

## Never do these
- Never run `git commit`, `git push`, `git reset`, `git rebase` or force anything. I commit and push myself.
- Never open, read, edit or print `.env` or any real secret. The app may load `.env` at runtime; you only edit `.env.example` with placeholder values.
- Diagnostics must never print any part of a secret (passwords, tokens, URLs containing credentials) — print only yes/no checks.
- Tests must use `TEST_DATABASE_URL` only; never touch the dev database from tests.
- Never connect to or modify a production database or deployed service.
- Never edit an Alembic migration that has already been committed; create a new one.
- Never disable or weaken SSRF protection, rate limits, or auth checks to make a test pass.
- Never render fetched page content as HTML in the frontend (no `dangerouslySetInnerHTML`).
- Never stop or reconfigure the Windows PostgreSQL service; other projects use it.

## Non-negotiable rules from the design
- Every private query is scoped by `user_id`; other users' resources return 404 (§8.5).
- Fetching: http/https only, ports 80/443, reject non-public IPs after DNS resolution, re-check every redirect, 15 s timeout, 2 MB limit (§6.3, §11).
- Baseline (first) check never sends an alert (§6.4).
- A change and its notifications are written in one transaction; `UNIQUE(change_id, channel)` (§6.4–6.5).
- Store timestamps as UTC `timestamptz`. Never log page content, tokens or passwords.
- API errors use `{"error": {"code", "message", "details"}}` (§9.1).
- The frontend only calls `/api/v1/...` on its own origin; never hardcode the API host.

## Code style
- Python: type hints everywhere, ruff-formatted, small functions, domain logic in `service.py`, not in route handlers. No `assert` in app code (use `typing.cast` or explicit checks).
- TypeScript: strict mode, no `any`, API types in `src/api/types.ts`.
- Commit-sized changes: if a task grows beyond ~300 changed lines, stop and propose splitting it.

## Current status (update at the end of every task; owner reviews)
- Phase 0:
  - [x] Repo, .gitignore (docs/* ignored, docs/adr tracked), CLAUDE.md
  - [x] Native Postgres: user `pagewatcher`, databases `pagewatch` + `pagewatch_test`
  - [x] API skeleton: config, db, errors, `/api/v1/healthz`, `/api/v1/readyz`, `/api/docs`, `dbshell` (9 tests passing)
  - [x] Web skeleton: Vite + React + TS, Tailwind, Router, TanStack Query, `/api` proxy, API status page, 404 page
  - [x] Replace `assert` in `apps/api/app/errors.py` (`typing.cast`; error-handler tests for 405/422/500, 12 tests passing)
  - [x] CI (GitHub Actions): `.github/workflows/ci.yml` — backend (uv, ruff, mypy, pytest against a
    Postgres 18 service container) and frontend (npm ci, lint, typecheck, test, build); README badge
  - [ ] First deploy (Vercel + Render/Railway)
- Decisions made: Python 3.14, Node 26 (engines >=22.12), TypeScript 6.0 (typescript-eslint not yet on TS 7),
  native Postgres on Windows, uv, npm, monorepo, health checks under `/api/v1/`.
- Known follow-ups: `/readyz` worker-heartbeat check (Phase 3); CI: add `alembic upgrade head` before
  pytest once Alembic is added; add `pytest-cov` and `pytest --cov` (Phase 1, engine tests);
  e2e CI job (docker compose + Playwright, §14.2); consider Dependabot for GitHub Actions versions.
- Next task: First deploy (Vercel + Render/Railway).
