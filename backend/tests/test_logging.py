"""Tests for the JSON logs and the request id."""

import json
import logging
import uuid
from collections.abc import Callable, Iterator

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.types import Receive, Scope, Send

from app.core.logging import (
    JsonFormatter,
    RequestLogMiddleware,
    TextFormatter,
    configure_logging,
)

type LogLines = Callable[[], list[dict[str, object]]]


@pytest.fixture
def log_lines() -> Iterator[LogLines]:
    """A function that returns every log line until now, as it looks in production."""
    lines: list[str] = []

    class ListHandler(logging.Handler):
        def emit(self, record: logging.LogRecord) -> None:
            lines.append(self.format(record))

    handler = ListHandler()
    handler.setFormatter(JsonFormatter())
    app_logger = logging.getLogger("app")
    app_logger.addHandler(handler)
    # The migrations in conftest.py set the level of all logs to WARNING.
    app_logger.setLevel(logging.INFO)
    yield lambda: [json.loads(line) for line in lines]
    app_logger.removeHandler(handler)
    app_logger.setLevel(logging.NOTSET)


def test_a_request_logs_one_line_with_the_id_from_the_response(
    client: TestClient, log_lines: LogLines
) -> None:
    response = client.get("/api/v1/tasks?search=private")

    (line,) = log_lines()
    assert line["request_id"] == response.headers["X-Request-ID"]
    assert (line["method"], line["path"], line["status"]) == ("GET", "/api/v1/tasks", 401)
    assert "private" not in str(line)


def test_every_request_has_its_own_id(client: TestClient) -> None:
    ids = {client.get("/health").headers["X-Request-ID"] for _ in range(2)}

    assert len(ids) == 2


def test_a_login_does_not_log_the_email_or_the_password(
    client: TestClient, log_lines: LogLines
) -> None:
    client.post("/api/v1/auth/login", data={"username": "sara@example.com", "password": "geheim"})

    assert log_lines()
    assert "sara" not in str(log_lines())
    assert "geheim" not in str(log_lines())


def test_a_successful_health_check_is_not_logged(client: TestClient, log_lines: LogLines) -> None:
    client.get("/health")

    assert log_lines() == []


def test_an_unexpected_error_is_logged_but_not_shown(log_lines: LogLines) -> None:
    app = FastAPI()
    app.add_middleware(RequestLogMiddleware)

    @app.get("/bug")
    def bug() -> None:
        raise RuntimeError("secret detail")

    response = TestClient(app).get("/bug")

    request_id = response.headers["X-Request-ID"]
    assert uuid.UUID(request_id)
    assert response.status_code == 500
    assert response.json() == {
        "detail": f"Something went wrong on our side. Request ID: {request_id}"
    }
    error, finished = log_lines()
    assert "secret detail" in str(error["exception"])
    assert error["request_id"] == finished["request_id"] == request_id
    assert finished["status"] == 500


def test_an_error_after_the_response_started_is_raised_again(log_lines: LogLines) -> None:
    async def broken_app(scope: Scope, receive: Receive, send: Send) -> None:
        await send({"type": "http.response.start", "status": 200, "headers": []})
        raise RuntimeError("too late")

    with pytest.raises(RuntimeError, match="too late"):
        TestClient(RequestLogMiddleware(broken_app)).get("/")

    assert [line["message"] for line in log_lines()] == ["Unhandled error", "Request finished"]


def test_the_text_format_is_one_readable_line() -> None:
    record = logging.makeLogRecord({"msg": "Done", "levelname": "INFO", "fields": {"status": 200}})

    assert TextFormatter().format(record).endswith("INFO Done status=200")


def test_a_log_line_outside_a_request_has_no_request_id() -> None:
    entry = json.loads(JsonFormatter().format(logging.makeLogRecord({"msg": "Starting"})))

    assert entry["message"] == "Starting"
    assert "request_id" not in entry


@pytest.mark.parametrize(
    ("log_format", "formatter"), [("json", JsonFormatter), ("text", TextFormatter)]
)
def test_configure_logging_sends_uvicorn_through_our_handler(
    monkeypatch: pytest.MonkeyPatch, log_format: str, formatter: type[logging.Formatter]
) -> None:
    root = logging.getLogger()
    monkeypatch.setattr(root, "handlers", [])
    monkeypatch.setattr(root, "level", root.level)

    configure_logging(log_format)  # type: ignore[arg-type]

    (handler,) = root.handlers
    assert isinstance(handler.formatter, formatter)
    assert logging.getLogger("uvicorn.error").propagate
    assert logging.getLogger("uvicorn.access").disabled
