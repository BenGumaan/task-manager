"""HTTP routes for tasks.

The routes are thin: they translate HTTP into service calls, and service results
and errors back into HTTP. All business logic lives in app.services.tasks.

The service returns SQLAlchemy Task objects. `response_model=TaskRead` turns them into
JSON and sends only the fields that TaskRead has.

Every route needs a logged-in user (CurrentUser) and only works with the tasks of that user.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.db.session import DbSession
from app.models.task import Task
from app.routes.dependencies import CurrentUser
from app.schemas.task import TaskCreate, TaskListParams, TaskPage, TaskRead, TaskUpdate
from app.services import demo as demo_service
from app.services import tasks as task_service
from app.services.demo import DemoTaskLimitError
from app.services.tasks import TaskNotFoundError

router = APIRouter(prefix="/tasks", tags=["tasks"])

# A task id in the URL must be a valid UUID: /tasks/abc is a 422.
TaskId = Annotated[uuid.UUID, Path(description="The id of the task")]


def _not_found(error: TaskNotFoundError) -> HTTPException:
    """Turn the service error into the HTTP error that the client sees."""
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(error))


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(data: TaskCreate, db: DbSession, current_user: CurrentUser) -> Task:
    """Create a new task. It always starts with status "todo"."""
    try:
        demo_service.check_task_limit(db, current_user)
    except DemoTaskLimitError as error:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(error)) from None
    return task_service.create_task(db, current_user.id, data)


@router.get("", response_model=TaskPage)
def list_tasks(
    db: DbSession, current_user: CurrentUser, params: Annotated[TaskListParams, Query()]
) -> TaskPage:
    """Return one page of tasks: filter by status or priority, search the title, and sort.

    Default: newest first, 20 tasks per page.
    """
    tasks, total = task_service.list_tasks(db, current_user.id, params)
    return TaskPage(
        items=[TaskRead.model_validate(task) for task in tasks],
        total=total,
        limit=params.limit,
        offset=params.offset,
    )


@router.get("/{task_id}", response_model=TaskRead)
def get_task(task_id: TaskId, db: DbSession, current_user: CurrentUser) -> Task:
    """Return one task."""
    try:
        return task_service.get_task(db, current_user.id, task_id)
    except TaskNotFoundError as error:
        raise _not_found(error) from None


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: TaskId, data: TaskUpdate, db: DbSession, current_user: CurrentUser
) -> Task:
    """Change only the fields that the client sends."""
    try:
        return task_service.update_task(db, current_user.id, task_id, data)
    except TaskNotFoundError as error:
        raise _not_found(error) from None


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: TaskId, db: DbSession, current_user: CurrentUser) -> None:
    """Delete one task. The response has no body."""
    try:
        task_service.delete_task(db, current_user.id, task_id)
    except TaskNotFoundError as error:
        raise _not_found(error) from None
