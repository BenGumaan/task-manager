"""Shared pytest fixtures.

pytest loads this file automatically. Every test function can ask for a fixture
by using its name as a parameter, for example: `def test_something(client: TestClient)`.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A test client that sends HTTP requests to the app without a real server."""
    with TestClient(app) as test_client:
        yield test_client
