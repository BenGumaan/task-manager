"""Demo service: temporary accounts for visitors of the public website.

Everybody on the internet can start a demo, so this file also limits how much data the demos can
store: a maximum number of accounts, a maximum number of tasks, and a maximum age.
"""

import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.services.users import UNKNOWN_PASSWORD_HASH

DEMO_LIFETIME = timedelta(hours=24)
MAX_DEMO_USERS = 200
MAX_TASKS_PER_DEMO = 100

# Any fixed number works, but every lock in this app must have a different one.
_DEMO_LOCK_ID = 1


class DemoTaskLimitError(Exception):
    """Raised when a demo account has the maximum number of tasks."""

    def __init__(self) -> None:
        super().__init__(
            f"A demo account can have {MAX_TASKS_PER_DEMO} tasks. Delete a task to add a new one."
        )


def create_demo_user(db: Session) -> User:
    """Create a temporary account with example tasks. Old demo accounts are deleted first."""
    # Create one demo at a time. Otherwise two requests at the same moment could count the same
    # accounts and try to delete the same ones. The lock ends at the commit.
    db.execute(select(func.pg_advisory_xact_lock(_DEMO_LOCK_ID)))
    _delete_old_demo_users(db)

    user = User(
        email=f"demo-{uuid.uuid4()}@example.com",  # example.com never receives email
        hashed_password=UNKNOWN_PASSWORD_HASH,
        demo_expires_at=func.now() + DEMO_LIFETIME,
    )
    db.add(user)
    db.flush()  # Send the INSERT now, because the tasks need the id of the user.
    db.add_all(_example_tasks(user.id))
    db.commit()
    db.refresh(user)
    return user


def check_task_limit(db: Session, user: User) -> None:
    """Raise DemoTaskLimitError if this is a demo account that is full.

    Requests at the same moment can go a little over the limit. That is fine here: the limit only
    has to keep the database small.
    """
    if user.demo_expires_at is None:
        return
    count = db.scalar(select(func.count()).where(Task.owner_id == user.id)) or 0
    if count >= MAX_TASKS_PER_DEMO:
        raise DemoTaskLimitError


def _delete_old_demo_users(db: Session) -> None:
    """Delete the expired accounts, and the oldest ones if there is no place for a new one.

    Deleting the oldest is better than refusing a new visitor: otherwise one person could start
    200 demos and block the website for a day. PostgreSQL also deletes their tasks (CASCADE).
    """
    no_place_left = (
        select(User.id)
        .where(User.demo_expires_at.is_not(None))
        .order_by(User.demo_expires_at.desc(), User.id.desc())
        .offset(MAX_DEMO_USERS - 1)  # skip the newest ones, they may stay
    )
    db.execute(
        delete(User)
        .where(or_(User.demo_expires_at <= func.now(), User.id.in_(no_place_left)))
        .execution_options(synchronize_session=False)
    )


def _example_tasks(owner_id: uuid.UUID) -> list[Task]:
    """Tasks that show what the app can do. The due dates are always close to today."""
    today = datetime.now(UTC).date()
    return [
        Task(
            owner_id=owner_id,
            title="Start the demo",
            description="Done! You have your own account now.",
            status="done",
            priority="low",
        ),
        Task(
            owner_id=owner_id,
            title="Read the code on GitHub",
            description="github.com/BenGumaan/task-manager",
            priority="low",
        ),
        Task(
            owner_id=owner_id,
            title="Book train tickets to Utrecht",
            priority="medium",
            due_date=today + timedelta(days=7),
        ),
        Task(
            owner_id=owner_id,
            title="Prepare the presentation",
            description="Five slides are enough.\nPractise it once out loud.",
            status="in_progress",
            priority="high",
            due_date=today + timedelta(days=2),
        ),
        Task(
            owner_id=owner_id,
            title="Try the app: edit this task, or change its status",
            description="Then use the filters, search and sort above the list.",
            priority="high",
            due_date=today,
        ),
    ]
