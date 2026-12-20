"""Task service: the business logic for tasks.

Phase 1 stores tasks in memory (a dict). In Phase 2 this file will use PostgreSQL,
but the function names and types stay the same, so the routes do not change.

This file knows nothing about HTTP: no status codes, no HTTPException.
It raises TaskNotFoundError, and the route turns that into a 404.
"""

from app.schemas.task import TaskCreate, TaskRead, TaskUpdate


class TaskNotFoundError(Exception):
    """Raised when no task has the given id."""

    def __init__(self, task_id: int) -> None:
        super().__init__(f"Task {task_id} not found")
        self.task_id = task_id


# In-memory "database". The leading underscore means: private to this module.
# Other files must use the functions below, not these variables.
_tasks: dict[int, TaskRead] = {}
_next_id = 1


def create_task(data: TaskCreate) -> TaskRead:
    """Store a new task and return it.

    The server chooses the id, and a new task always starts with status "todo".
    """
    global _next_id  # We assign to the module variable, not create a local one.

    task = TaskRead(id=_next_id, status="todo", **data.model_dump())
    _tasks[task.id] = task
    _next_id += 1
    return task


def list_tasks() -> list[TaskRead]:
    """Return all tasks, ordered by id."""
    return sorted(_tasks.values(), key=lambda t: t.id)


def get_task(task_id: int) -> TaskRead:
    """Return one task. Raise TaskNotFoundError if it does not exist."""
    task = _tasks.get(task_id)
    if task is None:
        raise TaskNotFoundError(task_id)
    return task


def update_task(task_id: int, data: TaskUpdate) -> TaskRead:
    """Change only the fields the client sent, and return the updated task.

    Raise TaskNotFoundError if the task does not exist.
    """
    task = get_task(task_id)
    changes = data.model_dump(exclude_unset=True)  # Only the fields the client sent.
    updated = task.model_copy(update=changes)
    _tasks[task_id] = updated
    return updated


def delete_task(task_id: int) -> None:
    """Delete one task. Raise TaskNotFoundError if it does not exist."""
    get_task(task_id)  # Raises TaskNotFoundError when the id is unknown.
    del _tasks[task_id]


def clear_tasks() -> None:
    """Remove all tasks and restart the ids at 1. Only for tests."""
    global _next_id

    _tasks.clear()
    _next_id = 1
