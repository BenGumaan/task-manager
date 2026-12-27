# Task Manager

[![Backend CI](https://github.com/BenGumaan/task-manager/actions/workflows/backend-ci.yml/badge.svg?branch=main)](https://github.com/BenGumaan/task-manager/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/BenGumaan/task-manager/actions/workflows/frontend-ci.yml/badge.svg?branch=main)](https://github.com/BenGumaan/task-manager/actions/workflows/frontend-ci.yml)
[![Docker images](https://github.com/BenGumaan/task-manager/actions/workflows/images.yml/badge.svg?branch=main)](https://github.com/BenGumaan/task-manager/actions/workflows/images.yml)

A full-stack web app to manage your tasks, built with FastAPI, PostgreSQL, React and TypeScript.

**[Try the live demo](https://task-manager-demo-rd9b.onrender.com)** with one click, without registration. The first start can take about a minute, because the free server sleeps when nobody uses it.

![The task page with a form for a new task, filters, and three tasks](docs/images/tasks.png)

## Features

- Register, log in and log out
- Create, edit and delete tasks with a priority, a status and a due date
- Filter by status and priority, search in titles, sort, and use pages
- Every user sees only their own tasks
- Dark mode, and a layout for phones

## Tech stack

| Part | Tools |
|---|---|
| Backend | Python 3.14, FastAPI, Pydantic, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 18 |
| Frontend | React 19, TypeScript, Vite, TanStack Query, React Router |
| Tests | pytest, Vitest, React Testing Library, Playwright |
| Infrastructure | Docker, Docker Compose, nginx, Kubernetes (kind), Kustomize, Envoy Gateway |
| Code quality | Ruff, mypy, ESLint, Prettier, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    Browser["Browser<br>React app"] -->|"HTTP + JSON<br>Bearer token"| Nginx["nginx<br>serves the React files"]
    Nginx -->|"/api"| Routes
    subgraph API["FastAPI backend"]
        Routes["Routes<br>HTTP"] --> Services["Services<br>business logic"] --> Models["Models<br>SQLAlchemy"]
    end
    Models --> DB[("PostgreSQL")]
```

Some choices and the reasons for them:

- **Passwords are stored as Argon2 hashes.** Login returns a signed JWT that is valid for 30 minutes.
- **After 10 failed logins in 15 minutes, an email address has to wait** (`429 Too Many Requests`). The attempts are counted in PostgreSQL, so all copies of the backend share one count. The disadvantage: someone else can block your login for a short time.
- **The logs are JSON, and every request has an id.** The client gets it in the `X-Request-ID` header, so one id finds all log lines of a request. Emails, passwords and search texts are not logged.
- **A task of another user returns 404, not 403,** so the API does not show that the task exists.
- **The frontend types are generated from the API.** CI fails when they are out of date, so the frontend and the backend cannot drift apart.
- **The backend tests use a real PostgreSQL database,** because SQLite behaves differently. Each test runs in a transaction that is rolled back.
- **The containers run without root rights,** and only nginx and the database open a port, both only on your own computer.

## Run it on your computer

You only need [Docker](https://docs.docker.com/get-started/get-docker/). The commands are for Linux, macOS or WSL.

**1. Create the settings file** with a random password and secret key:

```bash
cp .env.example .env
sed -i.bak "s/^SECRET_KEY=.*/SECRET_KEY=$(openssl rand -hex 32)/" .env
sed -i.bak "s/change-me/$(openssl rand -hex 16)/" .env && rm .env.bak
```

**2. Build and start the app:**

```bash
docker compose up --build
```

Open <http://localhost:8080> and create an account. Stop the app with `Ctrl+C`. Your data stays in a Docker volume.

## Develop

For development, run only the database in Docker, so you see every code change immediately. You also need [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Node.js 26](https://nodejs.org/). Create the `.env` file first (step 1 above).

**Database and backend:**

```bash
docker compose up -d --wait db
cd backend
uv sync
uv run alembic upgrade head
uv run fastapi dev app/main.py
```

**Frontend**, in a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173>. The API documentation is at <http://localhost:8000/docs>.

## Run it on Kubernetes

You need Docker, [kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation) and [kubectl](https://kubernetes.io/docs/tasks/tools/). kind runs a Kubernetes cluster inside Docker. This script creates the cluster, builds the images and deploys the app:

```bash
./k8s/deploy-dev.sh
```

Open <http://localhost:8081>. Run the script again after a change. To see what is running:

```bash
kubectl --context kind-task-manager --namespace task-manager get pods
```

```mermaid
flowchart LR
    Browser --> Gateway["Gateway<br>(Envoy)"]
    Gateway -->|"/"| Frontend["frontend<br>2 pods"]
    Gateway -->|"/api"| Backend["backend<br>2 pods"]
    Backend --> DB[("db<br>StatefulSet")]
    Migrate["migrate<br>Job"] --> DB
```

- **Updates without downtime:** a new pod must be ready before an old one stops.
- **Migrations first:** new backend pods wait until the `migrate` Job has updated the database.
- **When the database is down,** the backend pods get no requests, but they do not restart.
- **All app pods follow the strictest Kubernetes security rules** (`restricted`).

`kind delete cluster --name task-manager` removes the cluster **and its data**.

## Public demo

[`render.yaml`](render.yaml) describes the free [public demo](https://task-manager-demo-rd9b.onrender.com): the frontend and the backend on [Render](https://render.com), and the database on [Neon](https://neon.com). A merge to `main` is deployed when all CI checks are green.

The demo runs with `DEMO_MODE=true` (backend) and `VITE_DEMO_MODE=true` (frontend):

- **No registration:** a visitor gets a temporary account with example tasks in one click. So the demo stores no email addresses or passwords of visitors.
- **Limits, because everybody can use it:** an account works for 24 hours and can have 100 tasks. There are at most 200 accounts, and a new visitor replaces the oldest one.
- **The server sleeps when nobody uses it.** The page wakes it up and explains the waiting time.

## Run the tests

The backend tests need the development database (`docker compose up -d --wait db`). They use their own test database, so your data is safe.

```bash
cd backend && uv run pytest --cov
```

```bash
cd frontend && npm test
```

The end-to-end tests use a real browser and the whole app. `e2e:up` starts a separate copy of the app on http://localhost:8090 with its own empty database, so your data is safe. `e2e:down` removes that copy and its database.

```bash
cd frontend
npx playwright install --with-deps --only-shell chromium   # only the first time
npm run e2e:up
npm run test:e2e
npm run e2e:down
```

## CI pipeline

GitHub Actions checks every pull request:

- **Backend and frontend:** lint, format, types, tests, and whether the migrations and the generated API types are up to date
- **Docker images:** build both images, start the whole app, run the end-to-end tests in a browser, and scan the images with Trivy. Serious security problems that have a fix stop the pipeline.
- **Kubernetes:** create a kind cluster, deploy the same images, and run the end-to-end tests again

After a merge to `main`, the tested images are published to the GitHub Container Registry. The tag is the full Git commit, so every version can be found and deployed again. Dependabot opens pull requests for updates every week.

## API overview

All paths start with `/api/v1`. Every request except register, login and demo needs the header `Authorization: Bearer <token>`.

| Method | Path | What it does |
|---|---|---|
| `POST` | `/auth/register` | Create an account |
| `POST` | `/auth/login` | Get an access token |
| `POST` | `/auth/demo` | Start a demo (only when `DEMO_MODE` is on) |
| `GET` | `/users/me` | Show the logged-in user |
| `GET` | `/tasks` | List tasks, with filters, sorting and pages |
| `POST` | `/tasks` | Create a task |
| `GET` | `/tasks/{id}` | Show one task |
| `PATCH` | `/tasks/{id}` | Change some fields of a task |
| `DELETE` | `/tasks/{id}` | Delete a task |

Outside `/api/v1`, `/health` shows that the app is running, and `/ready` also checks the database.

## Project structure

```
backend/
  app/          routes, services, models and schemas
  alembic/      database migrations
  tests/
frontend/
  src/api/      API client and generated types
  src/pages/    one component per page
  src/components/
  e2e/          end-to-end tests with Playwright
k8s/
  base/         the app on Kubernetes, the same for every environment
  overlays/dev/ what is different for the kind cluster
compose.yaml    the whole app: database, migrations, backend and frontend
```
