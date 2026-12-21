"""Tests for the readiness check: GET /ready."""

from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.db.session import get_db
from app.main import app


class _UnreachableDatabase:
    """A fake session that fails like PostgreSQL does when it is down."""

    def execute(self, *args: Any, **kwargs: Any) -> None:
        raise OperationalError("SELECT 1", {}, ConnectionRefusedError("connection refused"))


@pytest.fixture
def client_without_database() -> Iterator[TestClient]:
    """A test client whose database session always fails."""
    app.dependency_overrides[get_db] = _UnreachableDatabase
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_ready_returns_200_when_the_database_is_reachable(client: TestClient) -> None:
    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_ready_returns_503_when_the_database_is_down(
    client_without_database: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    response = client_without_database.get("/ready")

    assert response.status_code == 503
    # The client gets a short message, without internal details.
    assert response.json() == {"detail": "Database is not reachable"}
    # The team gets the details in the log.
    assert "Readiness check failed" in caplog.text
