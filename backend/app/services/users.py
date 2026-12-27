"""User service: registration and login. Like the task service, it knows nothing about HTTP."""

import secrets

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate
from app.services.login_attempts import clear_attempts, start_attempt

# The hash of a random password that nobody knows. It has two uses:
# - Login checks it when the email is unknown, so that login takes the same time as with a real
#   user. Otherwise an attacker could measure which email addresses have an account.
# - Demo accounts have it, so nobody can log in to them with a password.
UNKNOWN_PASSWORD_HASH = hash_password(secrets.token_urlsafe(32))


class EmailAlreadyRegisteredError(Exception):
    """Raised when an account with this email already exists."""


class InvalidCredentialsError(Exception):
    """Raised when the email or the password is wrong. It does not say which one."""


def register_user(db: Session, data: UserCreate) -> User:
    """Create a user. Raise EmailAlreadyRegisteredError if the email is taken."""
    user = User(email=data.email, hashed_password=hash_password(data.password.get_secret_value()))
    db.add(user)
    try:
        db.commit()
    except IntegrityError as error:
        # The unique constraint decides. Checking with a SELECT first is not enough: two
        # requests at the same moment could both see that the email is free.
        db.rollback()
        raise EmailAlreadyRegisteredError("Email is already registered") from error
    db.refresh(user)
    return user


def authenticate_user(db: Session, email: str, password: str) -> User:
    """Return the user if email and password are correct, or raise InvalidCredentialsError.

    Raise TooManyLoginAttemptsError after too many failed logins, also when the password is now
    correct. An unknown email has the same limit, so the limit does not show which emails exist.
    """
    start_attempt(db, email)
    user = db.scalar(select(User).where(User.email == email.lower()))
    hashed_password = user.hashed_password if user is not None else UNKNOWN_PASSWORD_HASH
    password_is_correct = verify_password(password, hashed_password)
    if user is None or not password_is_correct:
        raise InvalidCredentialsError("Incorrect email or password")
    clear_attempts(db, email)
    return user
