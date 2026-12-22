"""API tests for registration and login, and tests for the access tokens."""

import uuid
from datetime import timedelta
from typing import Any

import jwt
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import (
    InvalidAccessTokenError,
    create_access_token,
    decode_access_token,
    verify_password,
)
from app.models.user import User

REGISTER_URL = "/api/v1/auth/register"
LOGIN_URL = "/api/v1/auth/login"
EMAIL = "sara@example.com"
PASSWORD = "correct horse battery"


def register(client: TestClient, email: str = EMAIL) -> dict[str, Any]:
    response = client.post(REGISTER_URL, json={"email": email, "password": PASSWORD})
    assert response.status_code == 201, response.text
    body: dict[str, Any] = response.json()
    return body


# --- POST /auth/register -------------------------------------------------------------


def test_register_returns_the_user_without_any_password(client: TestClient) -> None:
    body = register(client, email="Sara@Example.com")

    assert body.keys() == {"id", "email", "created_at"}
    assert body["email"] == "sara@example.com"


def test_register_stores_only_a_hash(client: TestClient, db_session: Session) -> None:
    register(client)

    user = db_session.scalars(select(User)).one()

    assert user.hashed_password.startswith("$argon2id$")
    assert verify_password(PASSWORD, user.hashed_password)
    assert EMAIL not in repr(user)


def test_register_rejects_an_email_that_is_already_used(client: TestClient) -> None:
    register(client)

    response = client.post(REGISTER_URL, json={"email": "SARA@example.com", "password": PASSWORD})

    assert response.status_code == 409
    assert response.json() == {"detail": "Email is already registered"}


@pytest.mark.parametrize(
    "body",
    [
        pytest.param({"email": EMAIL}, id="missing password"),
        pytest.param({"email": "not-an-email", "password": PASSWORD}, id="invalid email"),
        pytest.param({"email": EMAIL, "password": "a" * 7}, id="password too short"),
        pytest.param({"email": EMAIL, "password": "a" * 129}, id="password too long"),
        pytest.param({"email": EMAIL, "password": PASSWORD, "is_admin": True}, id="extra field"),
    ],
)
def test_register_rejects_invalid_body(client: TestClient, body: dict[str, Any]) -> None:
    assert client.post(REGISTER_URL, json=body).status_code == 422


# --- POST /auth/login ----------------------------------------------------------------


def test_login_returns_a_token_for_the_user(client: TestClient) -> None:
    user = register(client)

    response = client.post(LOGIN_URL, data={"username": "Sara@example.com", "password": PASSWORD})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert decode_access_token(response.json()["access_token"]) == uuid.UUID(user["id"])


def test_login_gives_the_same_error_for_wrong_password_and_unknown_email(
    client: TestClient,
) -> None:
    register(client)

    wrong_password = client.post(LOGIN_URL, data={"username": EMAIL, "password": "wrong"})
    unknown_email = client.post(
        LOGIN_URL, data={"username": "nobody@example.com", "password": PASSWORD}
    )

    assert wrong_password.status_code == unknown_email.status_code == 401
    assert wrong_password.json() == unknown_email.json()
    assert wrong_password.headers["WWW-Authenticate"] == "Bearer"


# --- Access tokens -------------------------------------------------------------------


def test_decode_rejects_an_expired_token() -> None:
    token = create_access_token(uuid.uuid4(), expires_in=timedelta(seconds=-1))

    with pytest.raises(InvalidAccessTokenError):
        decode_access_token(token)


def test_decode_rejects_a_token_signed_with_another_key() -> None:
    claims = jwt.decode(create_access_token(uuid.uuid4()), options={"verify_signature": False})
    forged = jwt.encode(claims, "another-secret-key-of-an-attacker-123", algorithm="HS256")

    with pytest.raises(InvalidAccessTokenError):
        decode_access_token(forged)


# --- CORS ----------------------------------------------------------------------------


def test_cors_does_not_allow_an_unknown_website(client: TestClient) -> None:
    response = client.get("/health", headers={"Origin": "https://evil.example"})

    assert "access-control-allow-origin" not in response.headers
