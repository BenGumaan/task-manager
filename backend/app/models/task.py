"""The Task model: the `tasks` table in PostgreSQL.

This class describes the table. The Pydantic schemas in app/schemas/task.py describe the
API. They are separate on purpose: the table can get columns (for example an owner in
Phase 3) that the API never shows.
"""

import uuid
from datetime import date, datetime
from typing import get_args

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.schemas.task import DESCRIPTION_MAX_LENGTH, TITLE_MAX_LENGTH, Priority, Status


def _one_of(column: str, values: tuple[str, ...]) -> str:
    """Build a CHECK rule like: status IN ('todo', 'in_progress', 'done')."""
    allowed = ", ".join(f"'{value}'" for value in values)
    return f"{column} IN ({allowed})"


class Task(Base):
    __tablename__ = "tasks"
    __table_args__ = (
        # The allowed values come from the Literal types in the schemas, so the API and
        # the database always agree. Names become ck_tasks_status_valid and
        # ck_tasks_priority_valid (see the naming convention in app/db/base.py).
        CheckConstraint(_one_of("status", get_args(Status)), name="status_valid"),
        CheckConstraint(_one_of("priority", get_args(Priority)), name="priority_valid"),
    )

    # uuidv7() (new in PostgreSQL 18) starts with the time, so new ids sort after old ids.
    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))

    # Every task belongs to one user. CASCADE: deleting a user also deletes their tasks.
    # The index makes "all tasks of this user" fast; PostgreSQL does not add it by itself.
    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    title: Mapped[str] = mapped_column(String(TITLE_MAX_LENGTH))
    description: Mapped[str | None] = mapped_column(String(DESCRIPTION_MAX_LENGTH))
    status: Mapped[str] = mapped_column(String(20), server_default="todo")
    priority: Mapped[str] = mapped_column(String(20), server_default="medium")
    due_date: Mapped[date | None] = mapped_column(Date)

    # TIMESTAMPTZ: the moment in time, independent of the server's time zone.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # onupdate: SQLAlchemy sets a new time on every UPDATE that goes through the ORM.
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    def __repr__(self) -> str:
        """A short text for logs and debugging: <Task id=... title='...'>."""
        return f"<Task id={self.id} title={self.title!r}>"
