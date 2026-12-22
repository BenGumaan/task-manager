"""API tests for /api/v1/tasks.

Every test talks to the app over HTTP (through TestClient), so it checks the route,
the service, the schemas and the database together. Each test runs in a database
transaction that is rolled back afterwards (see tests/conftest.py).
"""

import uuid
from collections.abc import Callable
from typing import Any
from unittest.mock import ANY

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.task import Task

TASKS_URL = "/api/v1/tasks"


@pytest.fixture
def client(login_as: Callable[[str], TestClient]) -> TestClient:
    """In this file, `client` is logged in: every task endpoint needs a user."""
    return login_as("owner@example.com")


def create_task(client: TestClient, **fields: Any) -> dict[str, Any]:
    """Create a task through the API and return its JSON body.

    Tests call this in the Arrange step. Extra keyword arguments change the body,
    for example: create_task(client, priority="high").
    """
    response = client.post(TASKS_URL, json={"title": "Write tests", **fields})
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def unknown_id() -> str:
    """A valid UUID that no task has."""
    return str(uuid.uuid4())


# --- POST /tasks ---------------------------------------------------------------------


def test_create_task_returns_201_with_server_defaults(client: TestClient) -> None:
    response = client.post(TASKS_URL, json={"title": "  Buy milk  ", "due_date": "2026-12-31"})

    assert response.status_code == 201
    body = response.json()
    assert body == {
        "id": ANY,
        "title": "Buy milk",
        "description": None,
        "priority": "medium",
        "status": "todo",
        "due_date": "2026-12-31",
        "created_at": ANY,
        "updated_at": ANY,
    }
    assert uuid.UUID(body["id"]).version == 7  # Created by PostgreSQL's uuidv7().
    assert body["created_at"] is not None


def test_create_task_stores_the_task_in_the_database(
    client: TestClient, db_session: Session
) -> None:
    created = create_task(client, title="Saved for real")

    task = db_session.get(Task, uuid.UUID(created["id"]))

    assert task is not None
    assert task.title == "Saved for real"
    assert "Saved for real" in repr(task)


def test_create_task_gives_each_task_a_new_id(client: TestClient) -> None:
    first = create_task(client)
    second = create_task(client)

    assert first["id"] != second["id"]


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({}, id="missing title"),
        pytest.param({"title": ""}, id="empty title"),
        pytest.param({"title": "   "}, id="only spaces"),
        pytest.param({"title": "a" * 201}, id="title too long"),
        pytest.param({"title": None}, id="null title"),
        pytest.param({"title": "Ok", "description": "a" * 2001}, id="description too long"),
        pytest.param({"title": "Ok", "priority": "urgent"}, id="unknown priority"),
        pytest.param({"title": "Ok", "due_date": "2026-13-01"}, id="invalid date"),
        pytest.param({"title": "Ok", "status": "done"}, id="client sets status"),
        pytest.param({"title": "Ok", "id": unknown_id()}, id="client sets id"),
    ],
)
def test_create_task_rejects_invalid_body(client: TestClient, body: dict[str, Any]) -> None:
    response = client.post(TASKS_URL, json=body)

    assert response.status_code == 422
    assert client.get(TASKS_URL).json()["total"] == 0  # Nothing was stored.


# --- GET /tasks ----------------------------------------------------------------------
# Filtering, search, sorting and pagination are tested in test_task_list.py.


def test_list_tasks_is_empty_at_start(client: TestClient) -> None:
    response = client.get(TASKS_URL)

    assert response.status_code == 200
    assert response.json() == {"items": [], "total": 0, "limit": 20, "offset": 0}


def test_list_tasks_returns_newest_first_by_default(client: TestClient) -> None:
    first = create_task(client, title="First")
    second = create_task(client, title="Second")

    response = client.get(TASKS_URL)

    assert response.status_code == 200
    assert response.json()["items"] == [second, first]


# --- GET /tasks/{id} -----------------------------------------------------------------


def test_get_task_returns_the_task(client: TestClient) -> None:
    created = create_task(client, title="Read a book")

    response = client.get(f"{TASKS_URL}/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_task_returns_404_for_unknown_id(client: TestClient) -> None:
    task_id = unknown_id()

    response = client.get(f"{TASKS_URL}/{task_id}")

    assert response.status_code == 404
    assert response.json() == {"detail": f"Task {task_id} not found"}


@pytest.mark.parametrize("bad_id", ["abc", "123", "0"])
def test_get_task_rejects_invalid_id(client: TestClient, bad_id: str) -> None:
    response = client.get(f"{TASKS_URL}/{bad_id}")

    assert response.status_code == 422


# --- PATCH /tasks/{id} ---------------------------------------------------------------


def test_update_task_changes_only_the_sent_fields(client: TestClient) -> None:
    created = create_task(client, title="Old title", priority="high", due_date="2026-12-31")

    response = client.patch(f"{TASKS_URL}/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    # updated_at may change; every other field must stay the same.
    assert response.json() == {**created, "status": "done", "updated_at": ANY}


def test_update_task_stores_the_change(client: TestClient) -> None:
    created = create_task(client)

    client.patch(f"{TASKS_URL}/{created['id']}", json={"title": "New title"})

    stored = client.get(f"{TASKS_URL}/{created['id']}").json()
    assert stored["title"] == "New title"


def test_update_task_can_clear_optional_fields(client: TestClient) -> None:
    created = create_task(client, description="Some notes", due_date="2026-12-31")

    response = client.patch(
        f"{TASKS_URL}/{created['id']}", json={"description": None, "due_date": None}
    )

    assert response.status_code == 200
    assert response.json()["description"] is None
    assert response.json()["due_date"] is None


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"title": None}, id="null title"),
        pytest.param({"priority": None}, id="null priority"),
        pytest.param({"status": None}, id="null status"),
        pytest.param({"title": "   "}, id="only spaces"),
        pytest.param({"status": "finished"}, id="unknown status"),
        pytest.param({"id": unknown_id()}, id="client sets id"),
        pytest.param({"created_at": "2020-01-01T00:00:00Z"}, id="client sets created_at"),
    ],
)
def test_update_task_rejects_invalid_body(client: TestClient, body: dict[str, Any]) -> None:
    created = create_task(client)

    response = client.patch(f"{TASKS_URL}/{created['id']}", json=body)

    assert response.status_code == 422
    assert client.get(f"{TASKS_URL}/{created['id']}").json() == created  # Unchanged.


def test_update_task_returns_404_for_unknown_id(client: TestClient) -> None:
    response = client.patch(f"{TASKS_URL}/{unknown_id()}", json={"title": "New title"})

    assert response.status_code == 404


# --- DELETE /tasks/{id} --------------------------------------------------------------


def test_delete_task_returns_204_and_removes_the_task(client: TestClient) -> None:
    created = create_task(client)

    response = client.delete(f"{TASKS_URL}/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{TASKS_URL}/{created['id']}").status_code == 404


def test_delete_task_returns_404_for_unknown_id(client: TestClient) -> None:
    response = client.delete(f"{TASKS_URL}/{unknown_id()}")

    assert response.status_code == 404
