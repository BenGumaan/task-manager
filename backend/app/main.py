"""Entry point of the backend: this file creates the FastAPI application."""

import logging

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.core.config import get_settings
from app.db.session import DbSession
from app.routes import auth, tasks, users

API_PREFIX = "/api/v1"

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Task Manager API",
    version="0.1.0",
)

# Browsers block calls from another origin (another host or port) unless the API allows it.
# The frontend (http://localhost:5173) and the API (http://localhost:8000) differ in port.
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().cors_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(users.router, prefix=API_PREFIX)
app.include_router(tasks.router, prefix=API_PREFIX)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Liveness check: returns 200 when the app is running.

    Kubernetes calls this endpoint later (Phase 7) and restarts the app when it fails.
    It must stay simple and fast, so it does not check the database.
    """
    return {"status": "ok"}


@app.get(
    "/ready",
    tags=["health"],
    responses={
        status.HTTP_503_SERVICE_UNAVAILABLE: {"description": "The database is not reachable"}
    },
)
def ready(db: DbSession) -> dict[str, str]:
    """Readiness check: returns 200 only when the app can reach the database.

    Kubernetes sends traffic to the app only while this returns 200. When the database
    is down, it returns 503: the app is alive (no restart needed) but not ready.
    """
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        # Log the details for the team, but do not show them to the client.
        logger.exception("Readiness check failed: the database is not reachable")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database is not reachable"
        ) from None
    return {"status": "ready"}
