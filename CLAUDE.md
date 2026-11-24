# CLAUDE.md — PageWatch

## What this project is
PageWatch lets a signed-in user watch a specific part of a webpage (URL + optional CSS selector)
and get a Telegram or email alert with a diff when that part changes. It is a solo portfolio
project: the owner must be able to explain every line in an interview.

The full design is in `docs/PageWatch_Design_Document.pdf` (local only, git-ignored).
Read the relevant section before starting a task. Section numbers below refer to that document.

## Stack (do not change without asking)
- Frontend: React + TypeScript + Vite, React Router, TanStack Query, react-hook-form + zod, Tailwind. Hosted on Vercel.
- Backend: Python, FastAPI, SQLAlchemy 2.x (async) + asyncpg, Alembic, Pydantic v2, pydantic-settings.
- Database: PostgreSQL. It is also the job queue (`FOR UPDATE SKIP LOCKED`). No Redis, no Celery.
- Engine: httpx, selectolax, difflib, google-re2. Passwords: argon2-cffi.
- Tests: pytest, pytest-asyncio, respx, Vitest, Playwright. Quality: ruff, mypy, ESLint, tsc.
- Local dev: Docker Compose. CI: GitHub Actions. API + worker on Render/Railway.

## Repository layout
```
apps/api/            FastAPI app, worker, engine, alembic, tests
apps/web/            React SPA
apps/fixture-site/   tiny test website whose content tests can change
docs/                design doc (git-ignored) and docs/adr (tracked)
```
Backend module layout is in design doc §6.1–6.2. Keep the `engine/` package pure: no database access.

## Commands
(Fill these in as they are created. Keep them accurate.)
- Start everything locally: `docker compose up`
- Backend tests: `TBD`
- Backend lint/types: `TBD`
- Frontend tests/lint/types: `TBD`
- New migration: `TBD`

## How to work with me (the owner)
1. **Plan first.** For every task, explain the approach, files to touch, and tests to write. Wait for my approval before writing code.
2. **One module or endpoint per task.** Never build a whole phase in one go.
3. **Tests first** for engine, worker and API logic. Use test case IDs from design doc §13.2 (e.g. `SEC-01`) in test names or docstrings.
4. **Explain non-obvious code** in a short comment or in your reply. Prefer simple, readable code over clever code.
5. **Ask before** adding a dependency, changing the stack, changing the database schema beyond the task, or making any product decision listed in design doc §16.
6. When done, tell me: what changed, how to run it, how to test it by hand, and anything I should review closely.

## Never do these
- Never run `git commit`, `git push`, `git reset`, `git rebase` or force anything. I commit and push myself.
- Never create, read or print real secrets. Only edit `.env.example` with placeholder values.
- Never connect to or modify a production database or deployed service.
- Never edit an Alembic migration that has already been committed; create a new one.
- Never disable or weaken SSRF protection, rate limits, or auth checks to make a test pass.
- Never render fetched page content as HTML in the frontend (no `dangerouslySetInnerHTML`).

## Non-negotiable rules from the design
- Every private query is scoped by `user_id`; other users' resources return 404 (§8.5).
- Fetching: http/https only, ports 80/443, reject non-public IPs after DNS resolution, re-check every redirect, 15 s timeout, 2 MB limit (§6.3, §11).
- Baseline (first) check never sends an alert (§6.4).
- A change and its notifications are written in one transaction; `UNIQUE(change_id, channel)` (§6.4–6.5).
- Store timestamps as UTC `timestamptz`. Never log page content, tokens or passwords.
- API errors use `{"error": {"code", "message", "details"}}` (§9.1).

## Code style
- Python: type hints everywhere, ruff-formatted, small functions, domain logic in `service.py`, not in route handlers.
- TypeScript: strict mode, no `any`, API types in `src/api/types.ts`.
- Commit-sized changes: if a task grows beyond ~300 changed lines, stop and propose splitting it.
