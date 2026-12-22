"""Tests for GET /api/v1/tasks: filtering, search, sorting and pagination."""

from collections.abc import Callable
from typing import Any

import pytest
from fastapi.testclient import TestClient

TASKS_URL = "/api/v1/tasks"


@pytest.fixture
def client(login_as: Callable[[str], TestClient]) -> TestClient:
    """In this file, `client` is logged in: every task endpoint needs a user."""
    return login_as("owner@example.com")


def create_tasks(client: TestClient, *bodies: dict[str, Any]) -> None:
    """Create several tasks through the API, in the given order."""
    for body in bodies:
        response = client.post(TASKS_URL, json=body)
        assert response.status_code == 201, response.text


def titles(client: TestClient, query: str = "") -> list[str]:
    """GET /tasks with a query string, and return only the titles, in order."""
    response = client.get(f"{TASKS_URL}?{query}")
    assert response.status_code == 200, response.text
    return [task["title"] for task in response.json()["items"]]


# --- Filtering -----------------------------------------------------------------------


def test_filter_by_status(client: TestClient) -> None:
    create_tasks(client, {"title": "Open"}, {"title": "Finished"})
    finished_id = client.get(f"{TASKS_URL}?search=Finished").json()["items"][0]["id"]
    client.patch(f"{TASKS_URL}/{finished_id}", json={"status": "done"})

    assert titles(client, "status=done") == ["Finished"]
    assert titles(client, "status=todo") == ["Open"]


def test_filter_by_priority(client: TestClient) -> None:
    create_tasks(client, {"title": "Urgent", "priority": "high"}, {"title": "Later"})

    assert titles(client, "priority=high") == ["Urgent"]


def test_filters_can_be_combined(client: TestClient) -> None:
    create_tasks(
        client,
        {"title": "Call the bank", "priority": "high"},
        {"title": "Call mum", "priority": "low"},
        {"title": "Pay rent", "priority": "high"},
    )

    assert titles(client, "priority=high&search=call") == ["Call the bank"]


# --- Search --------------------------------------------------------------------------


def test_search_finds_text_anywhere_in_the_title_ignoring_case(client: TestClient) -> None:
    create_tasks(client, {"title": "Buy MILK"}, {"title": "Milkshake"}, {"title": "Bread"})

    assert sorted(titles(client, "search=milk")) == ["Buy MILK", "Milkshake"]


def test_search_treats_percent_and_underscore_as_normal_text(client: TestClient) -> None:
    create_tasks(client, {"title": "Get 50% discount"}, {"title": "Get 50 euro"})

    # Without escaping, "%" would be a wildcard and match both titles.
    assert titles(client, "search=50%25") == ["Get 50% discount"]


# --- Sorting -------------------------------------------------------------------------


def test_sort_by_title_ignores_case(client: TestClient) -> None:
    create_tasks(client, {"title": "banana"}, {"title": "Cherry"}, {"title": "apple"})

    assert titles(client, "sort=title&order=asc") == ["apple", "banana", "Cherry"]
    assert titles(client, "sort=title&order=desc") == ["Cherry", "banana", "apple"]


def test_sort_by_priority_uses_importance_not_alphabet(client: TestClient) -> None:
    create_tasks(
        client,
        {"title": "Medium", "priority": "medium"},
        {"title": "High", "priority": "high"},
        {"title": "Low", "priority": "low"},
    )

    assert titles(client, "sort=priority&order=desc") == ["High", "Medium", "Low"]


def test_sort_by_due_date_puts_tasks_without_due_date_last(client: TestClient) -> None:
    create_tasks(
        client,
        {"title": "No date"},
        {"title": "Later", "due_date": "2027-02-01"},
        {"title": "Sooner", "due_date": "2027-01-01"},
    )

    assert titles(client, "sort=due_date&order=asc") == ["Sooner", "Later", "No date"]
    assert titles(client, "sort=due_date&order=desc") == ["Later", "Sooner", "No date"]


def test_sort_by_created_at_oldest_first(client: TestClient) -> None:
    create_tasks(client, {"title": "First"}, {"title": "Second"})

    assert titles(client, "sort=created_at&order=asc") == ["First", "Second"]


# --- Pagination ----------------------------------------------------------------------


def test_pagination_returns_one_page_and_the_total(client: TestClient) -> None:
    create_tasks(client, *({"title": f"Task {number}"} for number in range(1, 6)))

    response = client.get(f"{TASKS_URL}?sort=created_at&order=asc&limit=2&offset=2")

    assert response.status_code == 200
    body = response.json()
    assert [task["title"] for task in body["items"]] == ["Task 3", "Task 4"]
    assert body["total"] == 5  # All matching tasks, not only this page.
    assert body["limit"] == 2
    assert body["offset"] == 2


def test_pages_together_contain_every_task_exactly_once(client: TestClient) -> None:
    # All tasks get the same priority, so only the tie-breaker decides the order.
    create_tasks(client, *({"title": f"Task {number}"} for number in range(7)))

    seen: list[str] = []
    for offset in range(0, 7, 3):
        seen += titles(client, f"sort=priority&limit=3&offset={offset}")

    assert sorted(seen) == sorted(f"Task {number}" for number in range(7))


def test_total_counts_only_tasks_that_match_the_filter(client: TestClient) -> None:
    create_tasks(client, *({"title": f"High {n}", "priority": "high"} for n in range(3)))
    create_tasks(client, {"title": "Low", "priority": "low"})

    body = client.get(f"{TASKS_URL}?priority=high&limit=1").json()

    assert len(body["items"]) == 1
    assert body["total"] == 3


def test_offset_after_the_last_task_returns_an_empty_page(client: TestClient) -> None:
    create_tasks(client, {"title": "Only one"})

    body = client.get(f"{TASKS_URL}?offset=10").json()

    assert body["items"] == []
    assert body["total"] == 1


# --- Invalid query parameters --------------------------------------------------------


@pytest.mark.parametrize(
    "query",
    [
        pytest.param("limit=0", id="limit too small"),
        pytest.param("limit=101", id="limit too big"),
        pytest.param("offset=-1", id="negative offset"),
        pytest.param("limit=ten", id="limit not a number"),
        pytest.param("status=finished", id="unknown status"),
        pytest.param("priority=urgent", id="unknown priority"),
        pytest.param("sort=owner", id="unknown sort field"),
        pytest.param("order=up", id="unknown order"),
        pytest.param("search=", id="empty search"),
        pytest.param("stauts=todo", id="unknown parameter (typo)"),
    ],
)
def test_list_tasks_rejects_invalid_query(client: TestClient, query: str) -> None:
    response = client.get(f"{TASKS_URL}?{query}")

    assert response.status_code == 422
