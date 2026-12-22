"""Tests for get_current_user (app/routes/dependencies.py), through GET /users/me."""

import uuid
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password
from app.models.user import User

ME_URL = "/api/v1/users/me"


@pytest.fixture
def user(db_session: Session) -> User:
    """A user that is stored in the test database."""
    user = User(email="omar@example.com", hashed_password=hash_password("secret-password"))
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


def bearer(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def test_valid_token_returns_the_logged_in_user(client: TestClient, user: User) -> None:
    response = client.get(ME_URL, headers=bearer(create_access_token(user.id)))

    assert response.status_code == 200
    assert response.json()["id"] == str(user.id)
    assert response.json()["email"] == "omar@example.com"


def test_no_token_returns_401(client: TestClient) -> None:
    assert client.get(ME_URL).status_code == 401


def test_invalid_token_returns_401(client: TestClient) -> None:
    response = client.get(ME_URL, headers=bearer("not-a-token"))

    assert response.status_code == 401
    assert response.headers["WWW-Authenticate"] == "Bearer"


def test_expired_token_returns_401(client: TestClient, user: User) -> None:
    token = create_access_token(user.id, expires_in=timedelta(seconds=-1))

    assert client.get(ME_URL, headers=bearer(token)).status_code == 401


def test_token_of_a_user_that_does_not_exist_returns_401(client: TestClient) -> None:
    token = create_access_token(uuid.uuid4())

    assert client.get(ME_URL, headers=bearer(token)).status_code == 401
