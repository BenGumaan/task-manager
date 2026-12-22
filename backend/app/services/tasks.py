"""Task service: the business logic for tasks, stored in PostgreSQL.

This file knows nothing about HTTP: no status codes, no HTTPException.
It raises TaskNotFoundError, and the route turns that into a 404.

Every function gets the database session as its first parameter. The route receives
the session from FastAPI (Depends(get_db)) and passes it on. Tests pass a session
inside a transaction that is rolled back.

Every function also gets the owner_id of the logged-in user and only touches tasks of that
user. A task of another user raises TaskNotFoundError, as if it does not exist.
"""

import uuid
from typing import Any

from sqlalchemy import ColumnElement, asc, case, desc, func, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import SortField, TaskCreate, TaskListParams, TaskUpdate

# Sort priority by importance, not alphabetically ("high" < "low" < "medium").
_PRIORITY_RANK = case({"low": 1, "medium": 2, "high": 3}, value=Task.priority)

# What each `sort` value from the URL means in SQL.
_SORT_COLUMNS: dict[SortField, ColumnElement[Any]] = {
    "created_at": Task.created_at.expression,
    "due_date": Task.due_date.expression,
    "priority": _PRIORITY_RANK,
    "title": func.lower(Task.title),  # Not case-sensitive: "apple" before "Banana".
}


class TaskNotFoundError(Exception):
    """Raised when no task has the given id."""

    def __init__(self, task_id: uuid.UUID) -> None:
        super().__init__(f"Task {task_id} not found")
        self.task_id = task_id


def create_task(db: Session, owner_id: uuid.UUID, data: TaskCreate) -> Task:
    """Store a new task and return it.

    The database creates the id, the status ("todo") and the timestamps.
    """
    task = Task(**data.model_dump(), owner_id=owner_id)
    db.add(task)
    db.commit()
    db.refresh(task)  # Load the values that the database created (id, status, timestamps).
    return task


def list_tasks(db: Session, owner_id: uuid.UUID, params: TaskListParams) -> tuple[list[Task], int]:
    """Return one page of the user's tasks and the total number that match the filters."""
    query = select(Task).where(Task.owner_id == owner_id)
    if params.status is not None:
        query = query.where(Task.status == params.status)
    if params.priority is not None:
        query = query.where(Task.priority == params.priority)
    if params.search is not None:
        # ILIKE '%text%'. autoescape: a "%" or "_" in the search text is a normal character,
        # not a wildcard.
        query = query.where(Task.title.icontains(params.search, autoescape=True))

    # Count before limit/offset, so the client knows how many pages there are.
    total = db.scalar(select(func.count()).select_from(query.subquery())) or 0

    direction = asc if params.order == "asc" else desc
    query = query.order_by(
        direction(_SORT_COLUMNS[params.sort]).nulls_last(),  # Tasks without due date last.
        # Tie-breaker: tasks with the same value always come in the same order, so a task
        # never shows up on two pages. UUIDv7 ids follow the creation order.
        direction(Task.id),
    )
    tasks = db.scalars(query.limit(params.limit).offset(params.offset)).all()
    return list(tasks), total


def get_task(db: Session, owner_id: uuid.UUID, task_id: uuid.UUID) -> Task:
    """Return one task. Raise TaskNotFoundError if this user has no task with this id."""
    task = db.scalar(select(Task).where(Task.id == task_id, Task.owner_id == owner_id))
    if task is None:
        raise TaskNotFoundError(task_id)
    return task


def update_task(db: Session, owner_id: uuid.UUID, task_id: uuid.UUID, data: TaskUpdate) -> Task:
    """Change only the fields the client sent, and return the updated task.

    Raise TaskNotFoundError if the task does not exist.
    """
    task = get_task(db, owner_id, task_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)  # Load the new updated_at from the database.
    return task


def delete_task(db: Session, owner_id: uuid.UUID, task_id: uuid.UUID) -> None:
    """Delete one task. Raise TaskNotFoundError if it does not exist."""
    task = get_task(db, owner_id, task_id)
    db.delete(task)
    db.commit()
