from fastapi.testclient import TestClient


def test_health_returns_ok(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {"status": "ok"}


def test_health_rejects_post(client: TestClient) -> None:
    response = client.post("/health")

    assert response.status_code == 405

    assert response.json() == {"detail": "Method Not Allowed"}


def test_the_website_can_reach_the_health_check(client: TestClient) -> None:
    """The website reaches only paths that start with /api."""
    assert client.get("/api/v1/health").json() == {"status": "ok"}
