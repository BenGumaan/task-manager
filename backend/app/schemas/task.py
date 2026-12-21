"""Pydantic schemas for tasks: the shape of data that goes in and out of the API.

- TaskCreate: the body of POST /tasks (what the client may send for a new task).
- TaskUpdate: the body of PATCH /tasks/{id} (every field is optional).
- TaskRead:   the response body (what the API sends back).

These schemas are separate from the database model (app/models/task.py), so the API
contract does not change when the database changes.
"""

import uuid
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Status = Literal["todo", "in_progress", "done"]
Priority = Literal["low", "medium", "high"]

TITLE_MAX_LENGTH = 200
DESCRIPTION_MAX_LENGTH = 2000


class TaskBase(BaseModel):
    """Fields that every task has. Shared by TaskCreate and TaskRead."""

    # Strip spaces from every string BEFORE the other checks run,
    # so "   " becomes "" and min_length=1 rejects it.
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    priority: Priority = "medium"
    due_date: date | None = None


class TaskCreate(TaskBase):
    """Request body for creating a task.

    It has no `id` (the server creates it) and no `status` (a new task is always "todo").
    """

    # Pydantic merges this with the parent config, so stripping still works.
    model_config = ConfigDict(extra="forbid")


class TaskUpdate(BaseModel):
    """Request body for a partial update (PATCH). Every field is optional.

    "Field not sent" means "do not change it". Use model_dump(exclude_unset=True)
    to get only the fields the client really sent.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: str | None = Field(default=None, min_length=1, max_length=TITLE_MAX_LENGTH)
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX_LENGTH)
    priority: Priority | None = None
    status: Status | None = None
    due_date: date | None = None

    @field_validator("title", "priority", "status")
    @classmethod
    def reject_null[T](cls, value: T | None) -> T:
        """Reject an explicit null for fields that a task must always have.

        A validator does not run for default values, only for values the client sent.
        So "not sent" is still allowed, but {"title": null} is a 422 error.
        description and due_date may be null: that clears them.
        """
        if value is None:
            raise ValueError("this field cannot be null")
        return value


class TaskRead(TaskBase):
    """Response body: a stored task, as the API returns it.

    from_attributes=True: Pydantic can read the values from a SQLAlchemy Task object
    (task.title, task.status, ...), not only from a dict.
    """

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    status: Status
    created_at: datetime
    updated_at: datetime


# --- Listing: query parameters and the paged response ---------------------------------

SortField = Literal["created_at", "due_date", "priority", "title"]
SortOrder = Literal["asc", "desc"]

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100


class TaskListParams(BaseModel):
    """Query parameters of GET /tasks, for example: ?status=todo&sort=due_date&limit=10.

    FastAPI reads them from the URL because the route uses Annotated[TaskListParams, Query()].
    extra="forbid": an unknown parameter (a typo like ?stauts=todo) is a 422, not ignored.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: Status | None = None
    priority: Priority | None = None
    search: str | None = Field(
        default=None,
        min_length=1,
        max_length=TITLE_MAX_LENGTH,
        description="Only tasks whose title contains this text (not case-sensitive)",
    )
    sort: SortField = "created_at"
    order: SortOrder = "desc"
    limit: int = Field(default=DEFAULT_PAGE_SIZE, ge=1, le=MAX_PAGE_SIZE)
    offset: int = Field(default=0, ge=0)


class TaskPage(BaseModel):
    """One page of tasks, plus the information that a client needs to show pagination."""

    items: list[TaskRead]
    total: int = Field(description="How many tasks match the filters, on all pages together")
    limit: int
    offset: int
