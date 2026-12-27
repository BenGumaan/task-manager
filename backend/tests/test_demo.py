"""API tests for the public demo: temporary accounts without registration."""

from datetime import timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.task import Task
from app.models.user import User
from app.services import demo

API = "/api/v1"


@pytest.fixture
def demo_client(test_app: FastAPI, client: TestClient) -> TestClient:
    """A client that is not logged in, for an app with DEMO_MODE on."""
    demo_settings = get_settings().model_copy(update={"demo_mode": True})
    test_app.dependency_overrides[get_settings] = lambda: demo_settings
    return client


def start_demo(client: TestClient) -> dict[str, str]:
    """Start a demo and return the headers of that visitor."""
    response = client.post(f"{API}/auth/demo")
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_a_visitor_gets_an_account_with_example_tasks(demo_client: TestClient) -> None:
    headers = start_demo(demo_client)

    page = demo_client.get(f"{API}/tasks", headers=headers).json()

    assert page["total"] == 5
    assert {task["status"] for task in page["items"]} == {"todo", "in_progress", "done"}
    assert page["items"][0]["title"].startswith("Try the app")


def test_visitors_do_not_see_the_tasks_of_each_other(demo_client: TestClient) -> None:
    sara = start_demo(demo_client)
    omar = start_demo(demo_client)

    task = demo_client.post(f"{API}/tasks", json={"title": "Only for Sara"}, headers=sara).json()

    assert demo_client.get(f"{API}/tasks/{task['id']}", headers=omar).status_code == 404
    assert demo_client.get(f"{API}/tasks", headers=omar).json()["total"] == 5


def test_the_account_expires_after_24_hours(demo_client: TestClient, db_session: Session) -> None:
    start_demo(demo_client)

    lifetime = db_session.scalar(select(User.demo_expires_at - User.created_at))

    assert lifetime == timedelta(hours=24)


def test_an_expired_account_and_its_tasks_are_deleted(
    demo_client: TestClient, db_session: Session
) -> None:
    old_visitor = start_demo(demo_client)
    db_session.execute(update(User).values(demo_expires_at=func.now()))
    db_session.commit()

    start_demo(demo_client)

    assert demo_client.get(f"{API}/tasks", headers=old_visitor).status_code == 401
    assert db_session.scalar(select(func.count()).select_from(Task)) == 5


def test_the_oldest_account_makes_place_for_a_new_visitor(
    demo_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(demo, "MAX_DEMO_USERS", 2)
    first, second, third = [start_demo(demo_client) for _ in range(3)]

    assert demo_client.get(f"{API}/tasks", headers=first).status_code == 401
    assert demo_client.get(f"{API}/tasks", headers=second).status_code == 200
    assert demo_client.get(f"{API}/tasks", headers=third).status_code == 200


def test_normal_accounts_are_never_deleted(
    demo_client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(demo, "MAX_DEMO_USERS", 1)
    db_session.add(User(email="sara@example.com", hashed_password="not-a-real-hash"))
    db_session.commit()

    start_demo(demo_client)
    start_demo(demo_client)

    normal_users = select(User.email).where(User.demo_expires_at.is_(None))
    assert db_session.scalars(normal_users).all() == ["sara@example.com"]


def test_a_demo_account_has_a_maximum_number_of_tasks(
    demo_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(demo, "MAX_TASKS_PER_DEMO", 6)
    headers = start_demo(demo_client)

    allowed = demo_client.post(f"{API}/tasks", json={"title": "Number 6"}, headers=headers)
    refused = demo_client.post(f"{API}/tasks", json={"title": "Number 7"}, headers=headers)

    assert allowed.status_code == 201
    assert refused.status_code == 403
    assert "Delete a task" in refused.json()["detail"]


def test_nobody_can_register_or_log_in_when_the_demo_is_on(demo_client: TestClient) -> None:
    """So the public website stores no email addresses or passwords."""
    account = {"email": "sara@example.com", "password": "correct horse battery"}

    register = demo_client.post(f"{API}/auth/register", json=account)
    login = demo_client.post(
        f"{API}/auth/login",
        data={"username": account["email"], "password": account["password"]},
    )

    assert register.status_code == 403
    assert login.status_code == 403


def test_the_demo_does_not_exist_when_it_is_off(client: TestClient) -> None:
    assert client.post(f"{API}/auth/demo").status_code == 404
