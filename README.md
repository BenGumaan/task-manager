# Task Manager

[![Backend CI](https://github.com/BenGumaan/task-manager/actions/workflows/backend-ci.yml/badge.svg?branch=main)](https://github.com/BenGumaan/task-manager/actions/workflows/backend-ci.yml)
[![Frontend CI](https://github.com/BenGumaan/task-manager/actions/workflows/frontend-ci.yml/badge.svg?branch=main)](https://github.com/BenGumaan/task-manager/actions/workflows/frontend-ci.yml)

A full-stack web app to manage your tasks, built with FastAPI, PostgreSQL, React and TypeScript.

![The task page with a form for a new task, filters, and three tasks](docs/images/tasks.png)

## Features

- Register, log in and log out
- Create, edit and delete tasks with a priority, a status and a due date
- Filter by status and priority, search in titles, sort, and use pages
- Every user sees only their own tasks

## Tech stack

| Part | Tools |
|---|---|
| Backend | Python 3.14, FastAPI, Pydantic, SQLAlchemy 2, Alembic |
| Database | PostgreSQL 18 |
| Frontend | React 19, TypeScript, Vite, TanStack Query, React Router |
| Tests | pytest, Vitest, React Testing Library |
| Code quality | Ruff, mypy, ESLint, Prettier, GitHub Actions |

## Architecture

```mermaid
flowchart LR
    Browser["Browser<br>React app"] -->|"HTTP + JSON<br>Bearer token"| Routes
    subgraph API["FastAPI backend"]
        Routes["Routes<br>HTTP"] --> Services["Services<br>business logic"] --> Models["Models<br>SQLAlchemy"]
    end
    Models --> DB[("PostgreSQL")]
```

Some choices and the reasons for them:

- **Passwords are stored as Argon2 hashes.** Login returns a signed JWT that is valid for 30 minutes.
- **A task of another user returns 404, not 403,** so the API does not show that the task exists.
- **The frontend types are generated from the API.** CI fails when they are out of date, so the frontend and the backend cannot drift apart.
- **The backend tests use a real PostgreSQL database,** because SQLite behaves differently. Each test runs in a transaction that is rolled back.

## Run it on your computer

You need [Docker](https://docs.docker.com/get-started/get-docker/), [uv](https://docs.astral.sh/uv/getting-started/installation/) and [Node.js 26](https://nodejs.org/). The commands are for Linux, macOS or WSL.

**1. Create the settings file** with a random password and secret key:

```bash
cp .env.example .env
sed -i.bak "s/^SECRET_KEY=.*/SECRET_KEY=$(openssl rand -hex 32)/" .env
sed -i.bak "s/change-me/$(openssl rand -hex 16)/" .env && rm .env.bak
```

**2. Start the database and the backend:**

```bash
docker compose up -d --wait db
cd backend
uv sync
uv run alembic upgrade head
uv run fastapi dev app/main.py
```

**3. Start the frontend** in a second terminal:

```bash
cd frontend
npm ci
npm run dev
```

Open <http://localhost:5173> and create an account. The API documentation is at <http://localhost:8000/docs>.

## Run the tests

The backend tests need the database from step 2. They use their own test database, so your data is safe.

```bash
cd backend && uv run pytest --cov
```

```bash
cd frontend && npm test
```

## API overview

All paths start with `/api/v1`. Every request except register and login needs the header `Authorization: Bearer <token>`.

| Method | Path | What it does |
|---|---|---|
| `POST` | `/auth/register` | Create an account |
| `POST` | `/auth/login` | Get an access token |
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
compose.yaml    PostgreSQL for development
```

## Next steps

- Run the whole app with Docker Compose
- End-to-end tests with Playwright
- Deployment on Kubernetes
