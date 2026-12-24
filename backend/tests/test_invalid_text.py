"""PostgreSQL cannot store the character with number 0. That is a client error, not a 500."""

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

ZERO = "\x00"


@pytest.mark.parametrize(
    ("method", "path", "options"),
    [
        pytest.param("POST", "/tasks", {"json": {"title": f"a{ZERO}b"}}, id="create task"),
        pytest.param("GET", "/tasks", {"params": {"search": f"a{ZERO}b"}}, id="search"),
        pytest.param(
            "POST", "/auth/login", {"data": {"username": f"a{ZERO}b", "password": "x"}}, id="login"
        ),
    ],
)
def test_a_zero_character_gives_422(
    login_as: Callable[[str], TestClient], method: str, path: str, options: dict[str, object]
) -> None:
    client = login_as("sara@example.com")

    response = client.request(method, f"/api/v1{path}", **options)  # type: ignore[arg-type]

    assert response.status_code == 422
    assert response.json() == {"detail": "The request contains text that cannot be stored."}
