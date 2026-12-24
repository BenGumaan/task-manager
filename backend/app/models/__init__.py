"""SQLAlchemy models (database tables).

Import every model here, for example `from app.models.task import Task`.
Alembic imports this package, so it can see all tables when it autogenerates migrations.
"""

from app.models.login_attempt import LoginAttempt
from app.models.task import Task
from app.models.user import User

__all__ = ["LoginAttempt", "Task", "User"]
