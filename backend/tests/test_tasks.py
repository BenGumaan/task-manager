"""API tests for /api/v1/tasks.

Every test talks to the app over HTTP (through TestClient), so it checks the route,
the service and the schemas together. The autouse fixture in conftest.py empties the
task store before each test.
"""

from typing import Any

import pytest
from fastapi.testclient import TestClient

TASKS_URL = "/api/v1/tasks"


def create_task(client: TestClient, **fields: Any) -> dict[str, Any]:
    """Create a task through the API and return its JSON body.

    Tests call this in the Arrange step. Extra keyword arguments change the body,
    for example: create_task(client, priority="high").
    """
    response = client.post(TASKS_URL, json={"title": "Write tests", **fields})
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


# --- POST /tasks ---------------------------------------------------------------------


def test_create_task_returns_201_with_server_defaults(client: TestClient) -> None:
    response = client.post(TASKS_URL, json={"title": "  Buy milk  ", "due_date": "2026-12-31"})

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "title": "Buy milk",
        "description": None,
        "priority": "medium",
        "status": "todo",
        "due_date": "2026-12-31",
    }


def test_create_task_gives_each_task_a_new_id(client: TestClient) -> None:
    first = create_task(client)
    second = create_task(client)

    assert second["id"] == first["id"] + 1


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
        pytest.param({"title": "Ok", "id": 42}, id="client sets id"),
    ],
)
def test_create_task_rejects_invalid_body(client: TestClient, body: dict[str, Any]) -> None:
    response = client.post(TASKS_URL, json=body)

    assert response.status_code == 422
    assert client.get(TASKS_URL).json() == []  # Nothing was stored.


# --- GET /tasks ----------------------------------------------------------------------


def test_list_tasks_is_empty_at_start(client: TestClient) -> None:
    response = client.get(TASKS_URL)

    assert response.status_code == 200
    assert response.json() == []


def test_list_tasks_returns_all_tasks_ordered_by_id(client: TestClient) -> None:
    first = create_task(client, title="First")
    second = create_task(client, title="Second")

    response = client.get(TASKS_URL)

    assert response.status_code == 200
    assert response.json() == [first, second]


# --- GET /tasks/{id} -----------------------------------------------------------------


def test_get_task_returns_the_task(client: TestClient) -> None:
    created = create_task(client, title="Read a book")

    response = client.get(f"{TASKS_URL}/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created


def test_get_task_returns_404_for_unknown_id(client: TestClient) -> None:
    response = client.get(f"{TASKS_URL}/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Task 999 not found"}


@pytest.mark.parametrize("bad_id", ["abc", "0", "-1"])
def test_get_task_rejects_invalid_id(client: TestClient, bad_id: str) -> None:
    response = client.get(f"{TASKS_URL}/{bad_id}")

    assert response.status_code == 422


# --- PATCH /tasks/{id} ---------------------------------------------------------------


def test_update_task_changes_only_the_sent_fields(client: TestClient) -> None:
    created = create_task(client, title="Old title", priority="high", due_date="2026-12-31")

    response = client.patch(f"{TASKS_URL}/{created['id']}", json={"status": "done"})

    assert response.status_code == 200
    assert response.json() == {**created, "status": "done"}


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
        pytest.param({"id": 42}, id="client sets id"),
    ],
)
def test_update_task_rejects_invalid_body(client: TestClient, body: dict[str, Any]) -> None:
    created = create_task(client)

    response = client.patch(f"{TASKS_URL}/{created['id']}", json=body)

    assert response.status_code == 422
    assert client.get(f"{TASKS_URL}/{created['id']}").json() == created  # Unchanged.


def test_update_task_returns_404_for_unknown_id(client: TestClient) -> None:
    response = client.patch(f"{TASKS_URL}/999", json={"title": "New title"})

    assert response.status_code == 404


# --- DELETE /tasks/{id} --------------------------------------------------------------


def test_delete_task_returns_204_and_removes_the_task(client: TestClient) -> None:
    created = create_task(client)

    response = client.delete(f"{TASKS_URL}/{created['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"{TASKS_URL}/{created['id']}").status_code == 404


def test_delete_task_returns_404_for_unknown_id(client: TestClient) -> None:
    response = client.delete(f"{TASKS_URL}/999")

    assert response.status_code == 404
