"""Entry point of the backend: this file creates the FastAPI application."""

from fastapi import FastAPI

from app.routes import tasks

API_PREFIX = "/api/v1"

app = FastAPI(
    title="Task Manager API",
    version="0.1.0",
)

app.include_router(tasks.router, prefix=API_PREFIX)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Liveness check: returns 200 when the app is running.

    Kubernetes calls this endpoint later (Phase 7). It must stay simple and fast,
    so it does not check the database. The /ready endpoint (Phase 2) does that.
    """
    return {"status": "ok"}
