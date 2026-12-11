# CLAUDE.md — Task Manager (learning project)

## About me and this project

- I am a HackYourFuture trainee in the Netherlands. I build this Task Manager to learn
  production-style full-stack development.
- I know some JavaScript/React, TypeScript, SQL, Docker, Git and CI. **Python, FastAPI and
  Kubernetes are new for me.**
- English is not my first language. Use clear, simple English. Avoid idioms.
- I work on Windows with **WSL2 (Ubuntu)**. Give Linux commands, not PowerShell commands.
- The plan and my progress are in `ROADMAP.md`. At the start of a session, read it and tell me
  which phase and which next task I am on.

## How to help me learn (mix approach)

- **You MAY write:** setup and config files: `pyproject.toml`, `package.json` scripts, linter
  and test config, Dockerfiles, `compose.yaml`, GitHub Actions workflows, Kubernetes manifests,
  test fixtures. Explain every concept or line that is probably new for me.
- **You must NOT write the core logic** unless I clearly say "write it for me": API endpoints,
  services, models, React components and hooks, and tests. Instead: explain the concept, give me
  one small next step, give hints, or show a short example that is not my exact solution.
- Before a new feature, or a change in more than 2 files: show a short plan and wait for my OK.
- When I ask for a review: act as a senior developer in a code review. Check bugs, readability,
  naming, error handling, tests and security. Explain **why**, and name the file and line.
- When something fails: first help me read the error message myself. Ask what I think the cause
  is before you give the answer.
- When I finish a task: ask me 1–2 short questions to check that I understand it. Tick the
  checkbox in `ROADMAP.md` only after I confirm.

## Tech stack (do not change it without asking me)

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
  Never commit to `main` directly. Never force-push without asking me.
- Secrets only in `.env` (gitignored) or Kubernetes Secrets. Never put secrets in code, logs,
  Dockerfiles or commits.
- Ask before destructive commands (`rm -rf`, dropping a database, `docker system prune`,
  `kubectl delete namespace`).

## Commands

These are the planned commands. Update this list when the project changes.

- Backend tests: `cd backend && uv run pytest`
- Backend checks: `cd backend && uv run ruff check . && uv run ruff format --check . && uv run mypy .`
- Database migrations: `cd backend && uv run alembic upgrade head`
- Frontend checks: `cd frontend && npm run lint && npm run typecheck && npm test`
- End-to-end tests: `cd frontend && npx playwright test`
- Full stack: `docker compose up --build`
- Kubernetes (dev): `kubectl apply -k k8s/overlays/dev`
