# CLAUDE.md — Task Manager

Project rules for AI coding assistants (and a short guide for human developers).

## About this project

A production-style Task Manager: users register, log in and manage their own tasks.
Backend: a FastAPI REST API with PostgreSQL. Frontend: React + TypeScript.
It runs with Docker Compose for development and on Kubernetes (kind) for deployment.

## Tech stack (do not change it without asking)

- **Backend:** Python 3.14, uv, FastAPI, Pydantic v2, pydantic-settings, SQLAlchemy 2.0
  (typed, sync), Alembic, psycopg 3, PyJWT, pwdlib (Argon2), pytest, pytest-cov, Ruff, mypy
- **Database:** PostgreSQL 18, also in tests (no SQLite)
- **Frontend:** Node.js 26 LTS, npm, Vite, React, TypeScript (strict), React Router,
  TanStack Query, openapi-typescript, Vitest, React Testing Library, MSW, Playwright,
  ESLint, Prettier
- **Infra:** Docker, Docker Compose, GitHub Actions, GHCR, kind, kubectl, Kustomize,
  Gateway API (Envoy Gateway)

## Conventions

- Monorepo: `backend/`, `frontend/`, `k8s/`, `.github/workflows/`
- API prefix: `/api/v1`. Health checks: `/health` (liveness) and `/ready` (checks the database).
- Backend layers: routes (thin) → services (logic) → models. Pydantic schemas stay separate
  from SQLAlchemy models.
- Type hints everywhere in Python. No `any` in TypeScript.
- Git: one branch per feature, Conventional Commits, a pull request for every change.
  Never commit to `main` directly. Never force-push without asking.
- Secrets only in `.env` (gitignored) or Kubernetes Secrets. Never put secrets in code, logs,
  Dockerfiles or commits.
- Ask before destructive commands (`rm -rf`, dropping a database, `docker system prune`,
  `kubectl delete namespace`).

## Commands

Some commands are planned and work only after their phase is built. Update this list when the
project changes.

- First setup: `cp .env.example .env` (then change the password in `.env`)
- Database (dev): `docker compose up -d db` (PostgreSQL 18; data stays in the `db-data` volume)
- Backend tests (need the database running): `cd backend && uv run pytest`
- Backend checks: `cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy .`
- Database migrations: `cd backend && uv run alembic upgrade head`
- New migration: `cd backend && uv run alembic revision --autogenerate -m "..."` (always read the file)
- Frontend (dev): `cd frontend && npm run dev` (needs the backend: `cd backend && uv run fastapi dev app/main.py`)
- Frontend checks: `cd frontend && npm run lint && npm run format:check && npm run typecheck && npm test`
- After a change in the API: `cd frontend && npm run generate:api` (updates `src/api/schema.d.ts`)
- End-to-end tests: `cd frontend && npm run e2e:up && npm run test:e2e && npm run e2e:down` (a separate copy of the app on port 8090)
- Full stack: `docker compose up --build`
- Public demo: `render.yaml` (Render + Neon); `DEMO_MODE=true` in the backend and `VITE_DEMO_MODE=true` in the frontend build
- Kubernetes (dev): `./k8s/deploy-dev.sh` (cluster, images and app; http://localhost:8081)
- Only the Kubernetes files: `kubectl apply -k k8s/overlays/dev` (delete the `migrate` Job first if it changed)
