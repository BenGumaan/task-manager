"""HTTP routes for tasks.

The routes are thin: they translate HTTP into service calls, and service results
and errors back into HTTP. All business logic lives in app.services.tasks.

The service returns SQLAlchemy Task objects. `response_model=TaskRead` turns them into
JSON and sends only the fields that TaskRead has.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status

from app.db.session import DbSession
from app.models.task import Task
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate
from app.services import tasks as task_service
from app.services.tasks import TaskNotFoundError

router = APIRouter(prefix="/tasks", tags=["tasks"])

# A task id in the URL must be a valid UUID: /tasks/abc is a 422.
TaskId = Annotated[uuid.UUID, Path(description="The id of the task")]


def _not_found(error: TaskNotFoundError) -> HTTPException:
    """Turn the service error into the HTTP error that the client sees."""
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: DbSession) -> Task:
    """Create a new task. It always starts with status "todo"."""
    return task_service.create_task(db, data)


@router.get("", response_model=list[TaskRead])
def list_tasks(db: DbSession) -> list[Task]:
    """Return all tasks, oldest first."""
    return task_service.list_tasks(db)


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: TaskId, db: DbSession) -> Task:
    """Return one task."""
    try:
        return task_service.get_task(db, task_id)
    except TaskNotFoundError as error:
        raise _not_found(error) from None


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(task_id: TaskId, data: TaskUpdate, db: DbSession) -> Task:
    """Change only the fields that the client sends."""
    try:
        return task_service.update_task(db, task_id, data)
    except TaskNotFoundError as error:
        raise _not_found(error) from None


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: TaskId, db: DbSession) -> None:
    """Delete one task. The response has no body."""
    try:
        task_service.delete_task(db, task_id)
    except TaskNotFoundError as error:
        raise _not_found(error) from None
