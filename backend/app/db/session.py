"""Database engine and sessions.

- The engine manages a pool of connections to PostgreSQL. There is one per app.
- A session is one "conversation" with the database. There is one per request.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

# create_engine does not connect yet; it connects on the first query.
# pool_pre_ping: test a pooled connection before using it, so a database restart
# does not cause errors on the first requests afterwards.
engine = create_engine(get_settings().database_url, pool_pre_ping=True)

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
