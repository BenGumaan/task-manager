"""Database engine and sessions.

- The engine manages a pool of connections to PostgreSQL. There is one per app.
- A session is one "conversation" with the database. There is one per request.
"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

# create_engine does not connect yet; it connects on the first query.
# pool_pre_ping: test a pooled connection before using it, so a database restart
# does not cause errors on the first requests afterwards.
# connect_timeout: give up after 3 seconds when the database does not answer. Without it, a
# request (and the /ready check) can wait for minutes.
# hide_parameters: errors do not show the values of a query, because errors go to the logs and
# the values can be an email address or a password hash.
engine = create_engine(
    get_settings().database_url,
    pool_pre_ping=True,
    hide_parameters=True,
    connect_args={"connect_timeout": 3},
)

# A factory that creates sessions bound to our engine.
# expire_on_commit=False: objects keep their loaded values after commit(), so the route
# can still return them without an extra query.
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def get_db() -> Iterator[Session]:
    """FastAPI dependency: one session per request, always closed afterwards.

    Use it in a route like this:  db: Annotated[Session, Depends(get_db)]
    Tests replace this function with a test session (see tests/conftest.py).
    """
    with SessionLocal() as session:
        yield session


# A reusable type for routes: `def my_route(db: DbSession)` instead of repeating
# `db: Annotated[Session, Depends(get_db)]` in every route.
DbSession = Annotated[Session, Depends(get_db)]
