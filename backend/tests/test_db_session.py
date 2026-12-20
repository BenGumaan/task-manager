"""Tests for the database setup itself (app/db/session.py)."""

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.db.session import get_db


def test_get_db_yields_a_working_session_and_closes_it() -> None:
    sessions = get_db()
    session = next(sessions)

    assert isinstance(session, Session)
    assert session.scalar(text("SELECT 1")) == 1

    # Ask for the next value: this runs the code after `yield`, so the `with` block closes
    # the session. get_db yields only once, so there is no next value.
    assert next(sessions, None) is None
    assert not session.in_transaction()
