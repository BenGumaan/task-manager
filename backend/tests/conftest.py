"""Shared pytest fixtures.

pytest loads this file automatically. Every test function can ask for a fixture
by using its name as a parameter, for example: `def test_something(client: TestClient)`.
"""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import tasks as task_service


@pytest.fixture(autouse=True)
def empty_task_store() -> Iterator[None]:
    """Give every test an empty task store, so tests never share data.

    autouse=True: pytest runs this for every test, without the test asking for it.
    The code after `yield` runs after the test, so the store is also clean afterwards.
    """
    task_service.clear_tasks()
    yield
    task_service.clear_tasks()


@pytest.fixture
def client() -> Iterator[TestClient]:
    """A test client that sends HTTP requests to the app without a real server."""
    with TestClient(app) as test_client:
        yield test_client
