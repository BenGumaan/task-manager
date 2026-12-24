"""Limits the number of failed logins, so nobody can guess a password by trying many.

The attempts are counted in the database and not in memory, because several copies of the app
can run at the same time (Kubernetes runs two). They must share one count.
"""

import math
from datetime import timedelta
from hashlib import sha256

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models.login_attempt import LoginAttempt

MAX_FAILED_LOGINS = 10
WINDOW = timedelta(minutes=15)


class TooManyLoginAttemptsError(Exception):
    """Raised when an email address has too many failed logins."""

    def __init__(self, retry_after: int) -> None:
        minutes = math.ceil(retry_after / 60)
        unit = "minute" if minutes == 1 else "minutes"
        super().__init__(f"Too many failed logins. Try again in {minutes} {unit}.")
        self.retry_after = retry_after  # in seconds


def start_attempt(db: Session, email: str) -> None:
    """Count this attempt, or raise TooManyLoginAttemptsError. Call it before the password check.

    The attempt is stored first and counted after that. If we counted first, 100 requests at the
    same moment could all see "0 failed logins" and all be allowed.
    """
    # Forget old attempts of everyone, so the table stays small.
    db.execute(delete(LoginAttempt).where(LoginAttempt.created_at <= func.now() - WINDOW))
    attempt = LoginAttempt(email_hash=_hash(email))
    db.add(attempt)
    db.commit()

    count, oldest, now = db.execute(
        select(func.count(), func.min(LoginAttempt.created_at), func.now()).where(
            LoginAttempt.email_hash == attempt.email_hash
        )
    ).one()
    if count > MAX_FAILED_LOGINS:
        # Do not count a refused attempt. Otherwise the waiting time would never end for a user
        # who keeps trying.
        db.delete(attempt)
        db.commit()
        raise TooManyLoginAttemptsError(max(1, math.ceil((oldest + WINDOW - now).total_seconds())))


def clear_attempts(db: Session, email: str) -> None:
    """Start again at zero. Call it after a successful login."""
    db.execute(delete(LoginAttempt).where(LoginAttempt.email_hash == _hash(email)))
    db.commit()


def _hash(email: str) -> str:
    return sha256(email.lower().encode()).hexdigest()
