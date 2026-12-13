# Task Manager — Learning Roadmap

A production-style Task Manager app, built step by step to learn **React, TypeScript, FastAPI,
PostgreSQL, testing, Docker, CI/CD and Kubernetes**.

- **Pace:** about 30 hours per week, so about 8 weeks in total
- **Approach (mix):** Claude Code writes setup and config files and explains them. You write the
  core logic (endpoints, components, tests), and Claude Code reviews your code.
- **Started:** 11 December 2026

**How to use this file**

- Tick a box (`[x]`) when a task is done, and commit the change. Claude Code reads this file,
  so it always knows where you are.
- Every phase ends with **Done when**. Start the next phase only when all of those are true.
- If a phase takes longer than planned, that is normal. Understanding is more important than speed.

---

## 1. What we build

### MVP (minimum viable product)

- Register, log in and log out (JWT tokens)
- Each user sees only their own tasks
- Create, read, update and delete tasks
- Task fields: title, description, status (`todo` / `in_progress` / `done`),
  priority (`low` / `medium` / `high`), due date
- Filter by status and priority, search in the title, sort by due date or created date, pagination
- Clear error messages and loading states in the UI

### Stretch goals (only after the MVP runs in Kubernetes)

- Labels / tags (many-to-many relation)
- Kanban board with drag and drop between status columns
- Highlight overdue tasks; a "due today" view
- Dark mode
- GitOps deployment with Argo CD
- Metrics with Prometheus and Grafana

---

## 2. Architecture

```
 Your browser
      │  http://localhost
      ▼
┌─────────────────── Kubernetes cluster (kind, on your laptop) ────────────────────┐
│  Gateway (Envoy Gateway)                                                         │
│     ├── /      ──▶  web  (React build, served by nginx)                          │
│     └── /api   ──▶  api  (FastAPI, 2 replicas) ──▶ postgres (StatefulSet + disk) │
└──────────────────────────────────────────────────────────────────────────────────┘

 git push ──▶ GitHub Actions: lint ─▶ test ─▶ build images ─▶ push to GHCR ─▶ deploy test (kind)
```

During daily development you use **Docker Compose** (db + api + web) instead of Kubernetes.
It is faster and simpler. Kubernetes comes in Phase 7.

---

## 3. Tech stack

| Area | Tool | Why |
|---|---|---|
| Dev environment | WSL2 + Ubuntu on Windows | Servers, Docker and Kubernetes run on Linux. This is the same as at most jobs. |
| Python | Python 3.14, managed with **uv** | 3.14 is stable and all libraries support it. uv does Python versions, virtual environments, packages and lock files in one fast tool. |
| Backend | FastAPI, Pydantic v2, pydantic-settings | Modern, typed, automatic API docs. |
| Database | PostgreSQL 18 | Version 19 is very new (November 2026). 18 has better support in tools and hosting. |
| ORM + migrations | SQLAlchemy 2.0 (typed), Alembic, psycopg 3 | The industry standard in Python. |
| Auth | PyJWT, pwdlib (Argon2) | passlib is no longer maintained. Argon2 is the modern password hash. |
| Backend quality | pytest, pytest-cov, Ruff (lint + format), mypy | |
| Frontend | Node.js 26 LTS, Vite, React, TypeScript (strict mode) | |
| Frontend data | React Router, TanStack Query, openapi-typescript | API types are generated from FastAPI, so frontend and backend never disagree. |
| Frontend quality | ESLint, Prettier, Vitest, React Testing Library, MSW | |
| End-to-end tests | Playwright | Tests in a real browser. |
| Containers | Docker Desktop (WSL2 engine), Docker Compose | |
| CI/CD | GitHub Actions, GitHub Container Registry (GHCR) | Free for public repos. |
| Kubernetes | kind, kubectl, Kustomize, Gateway API (Envoy Gateway) | ingress-nginx was retired in 2026. Gateway API is the recommended replacement. |

Let `uv` and `npm` install the latest versions of libraries. The lock files (`uv.lock`,
`package-lock.json`) pin the exact versions. Don't copy old version numbers from tutorials.

---

## 4. Repository structure

```
task-manager/
├── CLAUDE.md                # rules for Claude Code
├── ROADMAP.md               # this file
├── README.md
├── compose.yaml             # local development: db + api + web
├── .github/workflows/       # CI/CD pipelines
├── backend/
│   ├── pyproject.toml, uv.lock
│   ├── Dockerfile
│   ├── alembic/             # database migrations
│   ├── app/
│   │   ├── main.py          # creates the FastAPI app
│   │   ├── core/            # settings, security
│   │   ├── db/              # engine, session
│   │   ├── models/          # SQLAlchemy tables
│   │   ├── schemas/         # Pydantic request/response models
│   │   ├── services/        # business logic
│   │   └── api/             # routes (thin) + dependencies
│   └── tests/
├── frontend/
│   ├── package.json
│   ├── Dockerfile, nginx.conf
│   ├── src/                 # api/, components/, pages/, hooks/
│   └── e2e/                 # Playwright tests
└── k8s/
    ├── base/                # Deployments, Services, ConfigMaps, ...
    └── overlays/dev/        # settings for your local kind cluster
```

---

## 5. Plan overview

| Week | Phase | Main goal |
|---|---|---|
| 1 | 0 + 1 | Setup · Python and FastAPI basics · first tests · first CI |
| 2 | 2 | PostgreSQL, SQLAlchemy, Alembic |
| 3 | 3 | Users and authentication |
| 4 | 4 | React + TypeScript frontend |
| 5 | 5 | Frontend auth, frontend tests, end-to-end tests |
| 6 | 6 | Docker images and the full CI pipeline |
| 7 | 7 | Kubernetes |
| 8 | 8 | CD, production polish, portfolio |

---

## Phase 0 — Set up your Windows computer (day 1–2)

**Goal:** a Linux development environment on Windows where Python, Node, Docker, Git and
Claude Code all work.

> **Important:** keep your code in the Linux file system (`~/code/...`), **not** in `/mnt/c/...`.
> Files on the Windows drive are much slower in WSL and can cause permission problems.

- [x] **WSL2 + Ubuntu.** Open PowerShell as Administrator and run `wsl --install`. Restart the
  computer. Open "Ubuntu" from the Start menu and choose a Linux username and password.
  Check with `wsl -l -v` (in PowerShell): the VERSION must be `2`.
- [x] **Update Ubuntu and install basic tools** (in the Ubuntu terminal):
  ```bash
  sudo apt update && sudo apt upgrade -y
  sudo apt install -y build-essential git curl unzip
  ```
- [x] **VS Code.** Install VS Code on Windows and the **WSL** extension. Then, in Ubuntu,
  `code .` opens VS Code connected to Linux. Install these extensions "in WSL": Python, Ruff,
  ESLint, Prettier, Container Tools (Docker), YAML, Kubernetes.
- [x] **Docker Desktop for Windows.** Settings → General: turn on "Use the WSL 2 based engine".
  Settings → Resources → WSL integration: turn it on for Ubuntu. Test in Ubuntu:
  ```bash
  docker run hello-world
  ```
- [x] **Git and GitHub SSH key:**
  ```bash
  git config --global user.name "Your Name"
  git config --global user.email "you@example.com"
  git config --global init.defaultBranch main
  ssh-keygen -t ed25519 -C "you@example.com"
  cat ~/.ssh/id_ed25519.pub    # copy this PUBLIC key to GitHub → Settings → SSH and GPG keys
  ssh -T git@github.com        # test the connection
  ```
  Never share the private key (`id_ed25519` without `.pub`).
- [x] **uv and Python 3.14:**
  ```bash
  curl -LsSf https://astral.sh/uv/install.sh | sh
  # close and reopen the terminal
  uv python install 3.14
  uv --version
  ```
- [x] **Node.js 26 LTS with nvm.** Install nvm with the install command from
  https://github.com/nvm-sh/nvm (section "Installing and Updating"). Reopen the terminal, then:
  ```bash
  nvm install 26
  node -v && npm -v
  ```
- [x] **Claude Code inside Ubuntu** (not in PowerShell). Follow https://code.claude.com/docs/en/setup,
  section "Install in WSL". Test with `claude --version`.
- [x] **Create the project** and copy these two files into it:
  ```bash
  mkdir -p ~/code/task-manager && cd ~/code/task-manager
  git init
  cp /mnt/c/Users/<your-windows-name>/Downloads/CLAUDE.md .
  cp /mnt/c/Users/<your-windows-name>/Downloads/ROADMAP.md .
  ```
  Create an **empty** repository on GitHub (no README, no .gitignore), then:
  ```bash
  git add . && git commit -m "chore: add roadmap and Claude Code rules"
  git remote add origin git@github.com:<your-github-name>/task-manager.git
  git push -u origin main
  ```
- [ ] **Optional:** make a GitHub Project board with one issue per phase. You use a task manager
  to build a task manager.

You install kubectl and kind later, in Phase 7.

**Done when:**

- [x] These all work in Ubuntu: `docker run hello-world`, `uv run --python 3.14 python --version`,
  `node -v`, `git --version`, `claude --version`
- [x] Your repository is on GitHub with `CLAUDE.md` and `ROADMAP.md`

---

## Phase 1 — Python and FastAPI basics (week 1)

**Learn**

- Python for JavaScript developers: type hints, lists and dicts (vs arrays and objects),
  f-strings, functions, classes, dataclasses, `None` (vs `null`/`undefined`), exceptions
  (`try` / `except`), modules and imports, virtual environments
- FastAPI: path operations, path and query parameters, request bodies with Pydantic,
  response models, status codes, `HTTPException`, automatic docs at `/docs`, dependency
  injection with `Depends`
- pytest: test functions, `assert`, fixtures, FastAPI `TestClient`

**Claude Code provides:** backend project setup (`uv init`, `pyproject.toml` with Ruff, mypy and
pytest settings), app skeleton (`main.py` with `/health`), first GitHub Actions workflow
(Ruff + mypy + pytest).

**You write:**

- [ ] 1–2 hours of small Python exercises (ask Claude Code for exercises about lists of task dicts)
- [ ] Pydantic schemas: `TaskCreate`, `TaskUpdate`, `TaskRead`
- [ ] CRUD endpoints under `/api/v1/tasks`, stored in a Python dict in memory
- [ ] Tests for every endpoint: success, 404 (not found) and 422 (validation error)

**Done when:**

- [ ] You can explain what Pydantic does, what `Depends` does, and the difference between 404 and 422
- [ ] `uv run pytest` passes; `uv run ruff check .` and `uv run mypy .` show no errors
- [x] CI is green on GitHub for your first pull request

---

## Phase 2 — PostgreSQL, SQLAlchemy, Alembic (week 2)

**Learn:** SQLAlchemy 2.0 models (`Mapped[...]`), sessions and transactions, Alembic migrations
(autogenerate, upgrade, downgrade), indexes, UUID primary keys, timestamps, settings from
environment variables, layered code (route → service → database).

**Claude Code provides:** `compose.yaml` with PostgreSQL 18 and a volume, `.env.example`,
database session setup, Alembic setup, test database fixtures (each test runs in a transaction
that is rolled back), a Postgres service container in CI.

**You write:**

- [ ] `Task` model and the first migration
- [ ] Replace the in-memory dict with the database (service layer)
- [ ] Filtering (status, priority), search (title), sorting, pagination (`limit` / `offset`)
  with a total count
- [ ] Integration tests against a real PostgreSQL (not SQLite: test what runs in production)
- [ ] `/ready` endpoint that checks the database connection

**Done when:**

- [ ] `docker compose up db` + `uv run alembic upgrade head` creates your tables
- [ ] You can explain why migrations exist and why we don't use SQLite in tests
- [ ] CI runs the tests against PostgreSQL and is green

---

## Phase 3 — Users and authentication (week 3)

**Learn:** password hashing (Argon2), JWT access tokens (what is inside, expiry, signature),
the OAuth2 password flow in FastAPI, authentication vs authorization, foreign keys and
relationships, CORS.

**Claude Code provides:** settings for the secret key (from environment variables), CORS settings,
test helpers to create a logged-in user.

**You write:**

- [ ] `User` model + migration; `Task.owner_id` foreign key
- [ ] `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/users/me`
- [ ] A `get_current_user` dependency; all task endpoints need a logged-in user
- [ ] Users can only see and change their own tasks. Return 404 (not 403) for tasks of other
  users, so you don't show that the task exists.
- [ ] Tests: wrong password, expired token, no token, user A cannot read user B's task

**Done when:**

- [ ] You can draw and explain the full login flow
- [ ] No secret is in the code or in the Git history
- [ ] Backend test coverage is at least 85% (`uv run pytest --cov`)

---

## Phase 4 — React + TypeScript frontend (week 4)

You already know React, so focus on TypeScript and production patterns.

**Learn:** TypeScript for React (props types, union types like `'todo' | 'in_progress' | 'done'`,
generics, `unknown` vs `any`), strict mode, Vite, React Router, TanStack Query (queries,
mutations, cache invalidation), generating API types from the FastAPI OpenAPI schema,
environment variables in Vite.

**Claude Code provides:** Vite + React + TypeScript project, ESLint + Prettier, an
`openapi-typescript` script, a small API client (fetch wrapper with error handling), Vite proxy
to the backend, a frontend CI job.

**You write:**

- [ ] Task list page with filters, search, sorting and pagination
- [ ] Create, edit and delete tasks (forms with validation and error messages)
- [ ] Loading, empty and error states
- [ ] Reusable components (for example `TaskCard`, `StatusBadge`)

**Done when:**

- [ ] `npm run typecheck` shows zero errors and your code has no `any`
- [ ] When you change a backend schema and regenerate the types, TypeScript shows the error
  in the frontend
- [ ] You can explain how TanStack Query caching works

---

## Phase 5 — Frontend auth and testing (week 5)

**Learn:** storing tokens (in memory vs localStorage, and the trade-offs), protected routes,
the testing pyramid, React Testing Library (test like a user), MSW (a fake API for tests),
Playwright (tests in a real browser).

**Claude Code provides:** Vitest + React Testing Library + MSW setup, Playwright config,
a CI job that runs end-to-end tests against `docker compose`.

**You write:**

- [ ] Register, login and logout pages; protected routes; go to the login page on a 401 response
- [ ] Component tests for the forms and the task list (including error states)
- [ ] 3–5 Playwright tests for the main user journey:
  register → log in → create task → mark as done → delete

**Done when:**

- [ ] All tests are green locally and in CI
- [ ] You can explain the difference between unit, integration and end-to-end tests,
  and when to use each

---

## Phase 6 — Docker and the full CI pipeline (week 6)

**Learn:** Dockerfile instructions, layers and cache, multi-stage builds, small and safe images
(non-root user, no secrets in images, `.dockerignore`), health checks, Compose for the full
stack, GitHub Actions (jobs, caching, matrix, secrets), image tags (Git commit SHA vs `latest`),
GHCR.

**Claude Code provides:** first drafts of the Dockerfiles (backend with uv; frontend built with
Node and served by nginx), the full `compose.yaml`, a workflow that builds and pushes images,
Dependabot config.

**You do:**

- [ ] Explain every line of both Dockerfiles in your own words (as comments in the file)
- [ ] Make the images smaller: compare the sizes before and after
- [ ] `docker compose up --build` starts the whole app with one command
- [ ] Protect the `main` branch on GitHub: pull request + green CI required
- [ ] Scan the images for vulnerabilities in CI (for example with Trivy or Docker Scout)

**Done when:**

- [ ] Every merge to `main` pushes tagged images to GHCR
- [ ] A new developer can run the app with only Docker and `git clone` (test it in a new folder!)

---

## Phase 7 — Kubernetes (week 7)

**Learn:** cluster, node, pod, Deployment, ReplicaSet, Service, ConfigMap, Secret, StatefulSet
and PersistentVolumeClaim, Gateway API (Gateway + HTTPRoute), liveness and readiness probes,
resource requests and limits, Jobs, namespaces, Kustomize, debugging with `kubectl get`,
`describe`, `logs`, `exec` and `port-forward`.

**Claude Code provides:** a kind cluster config file, install steps for kubectl, kind and
Envoy Gateway, and a first draft of one Deployment as an example.

**You do:**

- [ ] Install kubectl and kind; create a cluster from the config file
- [ ] Get your images into the cluster (`kind load docker-image`, or pull from GHCR)
- [ ] PostgreSQL StatefulSet with a volume; a Secret for the password
- [ ] api Deployment (2 replicas) with probes on `/health` and `/ready`, resource limits,
  and config from a ConfigMap and a Secret
- [ ] A migration Job (`alembic upgrade head`) that runs before a new api version
- [ ] web Deployment, Services, Gateway and HTTPRoute (`/` → web, `/api` → api)
- [ ] Break things on purpose and fix them: wrong image tag, failing probe, missing Secret,
  delete a pod and watch Kubernetes create a new one

**Done when:**

- [ ] `kubectl apply -k k8s/overlays/dev` deploys the whole app and it works in your browser
- [ ] You can draw the path of one HTTP request from your browser to the database
- [ ] You can fix a `CrashLoopBackOff` on your own

---

## Phase 8 — CD, production polish and portfolio (week 8)

**Learn:** continuous delivery vs continuous deployment, deployment tests in CI, structured
logging, configuration per environment, rolling updates and rollbacks
(`kubectl rollout undo`), documentation for other developers.

**You do:**

- [ ] A CI job that creates a kind cluster in GitHub Actions, deploys the new images and runs
  smoke tests (and Playwright) against it
- [ ] JSON logs with a request ID; no passwords or tokens in the logs
- [ ] A rolling update without downtime; practise a rollback
- [ ] README: what the app does, a screenshot, the architecture diagram, how to run, test and
  deploy, and the decisions you made and why
- [ ] Stretch: Argo CD in your kind cluster (GitOps: the cluster pulls changes from Git)
- [ ] Stretch: deploy to a real cloud cluster (check the costs and free credits first)
- [ ] Add the project to your CV and LinkedIn. Describe only what you really built.

**Done when:**

- [ ] A merge to `main` is tested, built, scanned and deployed automatically
  (to the kind cluster in CI)
- [ ] You can give a 5-minute demo and answer "Why did you choose X?" for every tool

---

## Production habits (in every phase)

**Testing**

- Write tests together with the code, not later. When you fix a bug, write a test for it first.
- Backend: unit tests for services, integration tests for endpoints with a real database.
- Frontend: test behaviour (what the user sees and does), not implementation details.
- Coverage target: backend at least 85%. Meaningful tests matter more than the number.

**Git**

- Never commit to `main` directly. One branch per feature: `feat/task-filters`, `fix/login-error`.
- Small commits with Conventional Commits messages: `feat:`, `fix:`, `test:`, `docs:`,
  `chore:`, `refactor:`, `ci:`.
- Open a pull request for every change, even when you work alone. Ask Claude Code to review it
  before you merge.

**Security**

- Secrets only in `.env` (listed in `.gitignore`) or in Kubernetes Secrets. Commit only
  `.env.example` with fake values.
- Never paste real passwords, tokens or API keys into a chat.
- Validate all input (Pydantic does most of this), use parameterized queries (SQLAlchemy does
  this), and keep dependencies up to date (Dependabot).

**Working with AI**

- AI output can be wrong. Run the tests and read every diff before you commit.
- If you can't explain a line, ask Claude Code to explain it, or remove it.
- Once a week, build one small piece without AI to check what you really learned.

---

## Learning log

At the end of each day, write 3–5 lines: what you learned, what was hard, what you want to ask.
This is very useful for job interviews later.

| Date | What I learned | What was hard / questions |
|---|---|---|
| | | |

---

## Resources

- HYF learning hub: https://hub.hackyourfuture.nl/learn
- Python tutorial: https://docs.python.org/3/tutorial/
- uv: https://docs.astral.sh/uv/
- FastAPI tutorial: https://fastapi.tiangolo.com/tutorial/
- SQLAlchemy 2.0 tutorial: https://docs.sqlalchemy.org/en/20/tutorial/
- Alembic: https://alembic.sqlalchemy.org/
- TypeScript handbook: https://www.typescriptlang.org/docs/handbook/
- React: https://react.dev/learn
- TanStack Query: https://tanstack.com/query/latest
- React Testing Library: https://testing-library.com/docs/react-testing-library/intro/
- Playwright: https://playwright.dev/docs/intro
- Docker: https://docs.docker.com/get-started/
- GitHub Actions: https://docs.github.com/actions
- Kubernetes basics: https://kubernetes.io/docs/tutorials/kubernetes-basics/
- kind: https://kind.sigs.k8s.io/
- Gateway API: https://gateway-api.sigs.k8s.io/
- Envoy Gateway: https://gateway.envoyproxy.io/
- Claude Code setup: https://code.claude.com/docs/en/setup
