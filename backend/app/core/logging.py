"""Logging: every line is one JSON object, with the id of the request it belongs to.

People can read plain text, but programs can search JSON: "all lines with this request_id", or
"all requests with status 500".
"""

import json
import logging
import time
import uuid
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Literal

from starlette.datastructures import MutableHeaders
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

REQUEST_ID_HEADER = "X-Request-ID"
# Kubernetes and Docker call these every few seconds. Only log them when they fail.
HEALTH_PATHS = {"/health", "/ready", "/api/v1/health"}

# A ContextVar has a separate value for every request, also when many run at the same time.
_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)

logger = logging.getLogger(__name__)


class JsonFormatter(logging.Formatter):
    """Turns a log record into one line of JSON."""

    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "time": datetime.fromtimestamp(record.created, UTC).isoformat(timespec="milliseconds"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if request_id := _request_id.get():
            entry["request_id"] = request_id
        # Extra fields: logger.info("...", extra={"fields": {"status": 200}})
        entry.update(getattr(record, "fields", {}))
        if record.exc_info:
            entry["exception"] = self.formatException(record.exc_info)
        return json.dumps(entry, ensure_ascii=False)


class TextFormatter(logging.Formatter):
    """Turns a log record into one readable line, for development."""

    def __init__(self) -> None:
        super().__init__("%(asctime)s %(levelname)s %(message)s", datefmt="%H:%M:%S")

    def formatMessage(self, record: logging.LogRecord) -> str:  # noqa: N802 (name from logging)
        fields: dict[str, object] = getattr(record, "fields", {})
        details = "".join(f" {name}={value}" for name, value in fields.items())
        return super().formatMessage(record) + details


def configure_logging(log_format: Literal["json", "text"]) -> None:
    """Send all logs of the app and of uvicorn through one handler, in one format."""
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter() if log_format == "json" else TextFormatter())
    logging.basicConfig(level=logging.INFO, handlers=[handler], force=True)

    for name in ("uvicorn", "uvicorn.error"):
        uvicorn_logger = logging.getLogger(name)
        uvicorn_logger.handlers.clear()
        uvicorn_logger.propagate = True
    # RequestLogMiddleware replaces this one. It also knows the duration and the request id.
    logging.getLogger("uvicorn.access").disabled = True


class RequestLogMiddleware:
    """Gives every request an id, and logs one line when the request is finished.

    The client gets the id in the X-Request-ID header. With this id you find all log lines of
    that one request.
    """

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request_id = str(uuid.uuid4())
        token = _request_id.set(request_id)
        start = time.perf_counter()
        status: int | None = None  # None: no response was started

        async def send_with_id(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[REQUEST_ID_HEADER] = request_id
            await send(message)

        try:
            await self.app(scope, receive, send_with_id)
        except Exception:
            # A bug, or a database that is gone. The log gets the details, the client only the id.
            logger.exception("Unhandled error")
            if status is not None:
                raise  # The client already has a part of the response, so we cannot change it.
            response = JSONResponse(
                {"detail": f"Something went wrong on our side. Request ID: {request_id}"},
                status_code=500,
            )
            await response(scope, receive, send_with_id)
        finally:
            if scope["path"] not in HEALTH_PATHS or status != 200:
                self._log(scope, status, time.perf_counter() - start)
            _request_id.reset(token)

    def _log(self, scope: Scope, status: int | None, seconds: float) -> None:
        # Only the path. The part after "?" can hold private text, like a search.
        fields = {
            "method": scope["method"],
            "path": scope["path"],
            "status": status,
            "duration_ms": round(seconds * 1000, 1),
        }
        logger.info("Request finished", extra={"fields": fields})
