"""Shared pytest fixtures.

pytest loads this file automatically. Every test function can ask for a fixture
by using its name as a parameter, for example: `def test_something(client: TestClient)`.

Database tests run against a real PostgreSQL test database (TEST_DATABASE_URL):

1. Once per test run: create the test database if needed, empty it, and run all
   Alembic migrations. So every run also checks that the migrations work.
2. For every test: open a transaction, give the test a session inside it, and
   roll the transaction back afterwards. The database is empty again for the next test,
   even when the code under test calls commit().
"""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from alembic.config import Config
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, make_url, text
from sqlalchemy.orm import Session

from alembic import command
from app.core.config import get_settings
from app.core.security import create_access_token
from app.db.session import get_db
from app.main import app
from app.models.user import User

ALEMBIC_INI = Path(__file__).resolve().parents[1] / "alembic.ini"


def _create_database_if_missing(database_url: str) -> None:
    """Create the test database on the server, if it does not exist yet."""
    url = make_url(database_url)
    # CREATE DATABASE cannot run inside a transaction, and we cannot connect to a database
    # that does not exist yet. So connect to the default "postgres" database in AUTOCOMMIT.
    server_engine = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    try:
        with server_engine.connect() as connection:
            exists = connection.scalar(
                text("SELECT 1 FROM pg_database WHERE datname = :name"), {"name": url.database}
            )
            if not exists:
                quoted_name = connection.dialect.identifier_preparer.quote(str(url.database))
                connection.execute(text(f"CREATE DATABASE {quoted_name}"))
    finally:
        server_engine.dispose()


@pytest.fixture(scope="session")
def test_database_url() -> str:
    """The URL of the test database. Refuses to run against the development database."""
    settings = get_settings()
    url = settings.test_database_url
    if not url:
        pytest.fail("TEST_DATABASE_URL is not set. Copy .env.example to .env (repository root).")
    if make_url(url).database == make_url(settings.database_url).database:
        pytest.fail("TEST_DATABASE_URL must use a different database than DATABASE_URL.")
    return url


@pytest.fixture(scope="session")
def db_engine(test_database_url: str) -> Iterator[Engine]:
    """An engine for the test database, with an empty schema and all migrations applied."""
    _create_database_if_missing(test_database_url)
    engine = create_engine(test_database_url)

    # Start every test run from an empty database, then build it with the migrations.
    with engine.begin() as connection:
        connection.execute(text("DROP SCHEMA public CASCADE"))
        connection.execute(text("CREATE SCHEMA public"))

    alembic_config = Config(str(ALEMBIC_INI))
    alembic_config.set_main_option("sqlalchemy.url", test_database_url.replace("%", "%%"))
    command.upgrade(alembic_config, "head")

    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Iterator[Session]:
    """A session inside a transaction that is rolled back after the test.

    join_transaction_mode="create_savepoint": when the code calls session.commit(), only a
    SAVEPOINT is released. The outer transaction stays open, so the rollback below still
    removes everything that the test wrote.
    """
    with db_engine.connect() as connection:
        transaction = connection.begin()
        session = Session(
            bind=connection, join_transaction_mode="create_savepoint", expire_on_commit=False
        )
        try:
            yield session
        finally:
            session.close()
            transaction.rollback()


@pytest.fixture
def test_app(db_session: Session) -> Iterator[FastAPI]:
    """The app, but every route that uses `Depends(get_db)` gets the test session."""
    app.dependency_overrides[get_db] = lambda: db_session
    yield app
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_app: FastAPI) -> Iterator[TestClient]:
    """A test client that is NOT logged in. It needs no real server."""
    with TestClient(test_app) as test_client:
        yield test_client


@pytest.fixture
def login_as(test_app: FastAPI, db_session: Session) -> Callable[[str], TestClient]:
    """A function that creates a user and returns a client that is logged in as that user.

    Call it twice to test with two users:
        sara = login_as("sara@example.com")
        omar = login_as("omar@example.com")
    """

    def _login_as(email: str) -> TestClient:
        # These tests do not use the password, so skip the (slow) hashing.
        user = User(email=email, hashed_password="not-a-real-hash")
        db_session.add(user)
        db_session.commit()
        token = create_access_token(user.id)
        return TestClient(test_app, headers={"Authorization": f"Bearer {token}"})

    return _login_as
