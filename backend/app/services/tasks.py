"""Task service: the business logic for tasks, stored in PostgreSQL.

This file knows nothing about HTTP: no status codes, no HTTPException.
It raises TaskNotFoundError, and the route turns that into a 404.

Every function gets the database session as its first parameter. The route receives
the session from FastAPI (Depends(get_db)) and passes it on. Tests pass a session
inside a transaction that is rolled back.
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate, TaskUpdate


class TaskNotFoundError(Exception):
    """Raised when no task has the given id."""

    def __init__(self, task_id: uuid.UUID) -> None:
        super().__init__(f"Task {task_id} not found")
        self.task_id = task_id


def create_task(db: Session, data: TaskCreate) -> Task:
    """Store a new task and return it.

    The database creates the id, the status ("todo") and the timestamps.
    """
    task = Task(**data.model_dump())
    db.add(task)
    db.commit()
    db.refresh(task)  # Load the values that the database created (id, status, timestamps).
    return task


def list_tasks(db: Session) -> list[Task]:
    """Return all tasks, oldest first.

    UUIDv7 ids start with the creation time, so ordering by id is ordering by age.
    """
    return list(db.scalars(select(Task).order_by(Task.id)))


def get_task(db: Session, task_id: uuid.UUID) -> Task:
    """Return one task. Raise TaskNotFoundError if it does not exist."""
    task = db.get(Task, task_id)
    if task is None:
        raise TaskNotFoundError(task_id)
    return task


def update_task(db: Session, task_id: uuid.UUID, data: TaskUpdate) -> Task:
    """Change only the fields the client sent, and return the updated task.

    Raise TaskNotFoundError if the task does not exist.
    """
    task = get_task(db, task_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)  # Load the new updated_at from the database.
    return task


def delete_task(db: Session, task_id: uuid.UUID) -> None:
    """Delete one task. Raise TaskNotFoundError if it does not exist."""
    task = get_task(db, task_id)
    db.delete(task)
    db.commit()
