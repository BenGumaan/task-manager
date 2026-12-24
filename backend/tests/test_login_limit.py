"""API tests for the limit on failed logins."""

from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import func, select, update
from sqlalchemy.orm import Session

from app.models.login_attempt import LoginAttempt
from app.services import login_attempts
from app.services.login_attempts import WINDOW

EMAIL = "sara@example.com"
PASSWORD = "correct horse battery"
# Lower than in the app, because every wrong login needs a slow password check.
MAX_FAILED_LOGINS = 3


@pytest.fixture(autouse=True)
def sara(client: TestClient, monkeypatch: pytest.MonkeyPatch) -> None:
    """Every test in this file starts with the account of Sara, and a limit of 3."""
    monkeypatch.setattr(login_attempts, "MAX_FAILED_LOGINS", MAX_FAILED_LOGINS)
    response = client.post("/api/v1/auth/register", json={"email": EMAIL, "password": PASSWORD})
    assert response.status_code == 201


def login(client: TestClient, email: str = EMAIL, password: str = PASSWORD) -> Response:
    return client.post("/api/v1/auth/login", data={"username": email, "password": password})


def fail_logins(client: TestClient, times: int, email: str = EMAIL) -> None:
    for _ in range(times):
        assert login(client, email, "wrong").status_code == 401


def make_attempts_older(db: Session, age: timedelta) -> None:
    db.execute(update(LoginAttempt).values(created_at=func.now() - age))
    db.commit()


def test_too_many_failed_logins_block_even_the_correct_password(client: TestClient) -> None:
    fail_logins(client, MAX_FAILED_LOGINS)

    response = login(client)

    assert response.status_code == 429
    assert response.json() == {"detail": "Too many failed logins. Try again in 15 minutes."}
    assert response.headers["Retry-After"] == str(int(WINDOW.total_seconds()))


def test_the_last_allowed_attempt_can_still_log_in(client: TestClient) -> None:
    fail_logins(client, MAX_FAILED_LOGINS - 1)

    assert login(client).status_code == 200


def test_a_successful_login_starts_the_count_again(client: TestClient) -> None:
    fail_logins(client, MAX_FAILED_LOGINS - 1)
    login(client)

    fail_logins(client, MAX_FAILED_LOGINS)


def test_the_block_ends_and_refused_attempts_do_not_make_it_longer(
    client: TestClient, db_session: Session
) -> None:
    fail_logins(client, MAX_FAILED_LOGINS)
    make_attempts_older(db_session, WINDOW - timedelta(seconds=30))

    refused = login(client)
    assert refused.json() == {"detail": "Too many failed logins. Try again in 1 minute."}
    assert refused.headers["Retry-After"] == "30"

    make_attempts_older(db_session, WINDOW)
    assert login(client).status_code == 200


def test_old_attempts_are_deleted(client: TestClient, db_session: Session) -> None:
    fail_logins(client, MAX_FAILED_LOGINS)
    make_attempts_older(db_session, WINDOW)

    fail_logins(client, 1, "omar@example.com")

    assert db_session.scalar(select(func.count()).select_from(LoginAttempt)) == 1


def test_every_email_has_its_own_count(client: TestClient) -> None:
    fail_logins(client, MAX_FAILED_LOGINS, "omar@example.com")

    assert login(client).status_code == 200


def test_capital_letters_do_not_avoid_the_limit(client: TestClient) -> None:
    fail_logins(client, MAX_FAILED_LOGINS)

    assert login(client, EMAIL.upper(), "wrong").status_code == 429


def test_an_unknown_email_has_the_same_limit(client: TestClient) -> None:
    """Otherwise an attacker could see which email addresses have an account."""
    fail_logins(client, MAX_FAILED_LOGINS, "nobody@example.com")

    assert login(client, "nobody@example.com").status_code == 429
