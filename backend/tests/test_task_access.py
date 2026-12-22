"""Tests for who may use the task endpoints."""

import uuid
from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

TASKS_URL = "/api/v1/tasks"


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", ""),
        ("GET", ""),
        ("GET", f"/{uuid.uuid4()}"),
        ("PATCH", f"/{uuid.uuid4()}"),
        ("DELETE", f"/{uuid.uuid4()}"),
    ],
    ids=["create", "list", "get", "update", "delete"],
)
def test_task_endpoints_need_a_logged_in_user(client: TestClient, method: str, path: str) -> None:
    assert client.request(method, TASKS_URL + path).status_code == 401


# --- Two users -----------------------------------------------------------------------


@pytest.fixture
def sara(login_as: Callable[[str], TestClient]) -> TestClient:
    return login_as("sara@example.com")


@pytest.fixture
def omar(login_as: Callable[[str], TestClient]) -> TestClient:
    return login_as("omar@example.com")


@pytest.fixture
def saras_task(sara: TestClient) -> dict[str, Any]:
    """A task that belongs to Sara."""
    response = sara.post(TASKS_URL, json={"title": "Sara's private task"})
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


def test_user_cannot_read_a_task_of_another_user(
    omar: TestClient, saras_task: dict[str, Any]
) -> None:
    response = omar.get(f"{TASKS_URL}/{saras_task['id']}")

    # The same answer as for a task that does not exist, so Omar learns nothing.
    assert response.status_code == 404
    assert response.json() == {"detail": f"Task {saras_task['id']} not found"}


def test_user_cannot_update_a_task_of_another_user(
    sara: TestClient, omar: TestClient, saras_task: dict[str, Any]
) -> None:
    task_url = f"{TASKS_URL}/{saras_task['id']}"

    response = omar.patch(task_url, json={"title": "Changed by Omar"})

    assert response.status_code == 404
    assert sara.get(task_url).json() == saras_task  # Unchanged.


def test_user_cannot_delete_a_task_of_another_user(
    sara: TestClient, omar: TestClient, saras_task: dict[str, Any]
) -> None:
    task_url = f"{TASKS_URL}/{saras_task['id']}"

    response = omar.delete(task_url)

    assert response.status_code == 404
    assert sara.get(task_url).status_code == 200  # Still there.


def test_list_contains_only_your_own_tasks(
    sara: TestClient, omar: TestClient, saras_task: dict[str, Any]
) -> None:
    omars_task = omar.post(TASKS_URL, json={"title": "Omar's task"}).json()

    omars_page = omar.get(TASKS_URL).json()
    saras_page = sara.get(TASKS_URL).json()

    assert (omars_page["items"], omars_page["total"]) == ([omars_task], 1)
    assert (saras_page["items"], saras_page["total"]) == ([saras_task], 1)
