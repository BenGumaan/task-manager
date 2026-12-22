"""Password hashing and access tokens (JWT)."""

import uuid
from datetime import UTC, datetime, timedelta

import jwt
from pwdlib import PasswordHash

from app.core.config import get_settings

ALGORITHM = "HS256"

# Argon2id with safe default settings. Each hash also contains its own random salt.
_password_hash = PasswordHash.recommended()


class InvalidAccessTokenError(Exception):
    """Raised when a token is expired, changed, or not one of ours."""


def hash_password(password: str) -> str:
    """Return the Argon2 hash of a password. The hash cannot be turned back."""
    return _password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Check a password against a stored hash."""
    return _password_hash.verify(password, hashed_password)


def create_access_token(user_id: uuid.UUID, expires_in: timedelta | None = None) -> str:
    """Create a signed token for this user.

    The content is signed, not encrypted: everyone can read it. So it holds only the user id.
    """
    settings = get_settings()
    now = datetime.now(UTC)
    if expires_in is None:
        expires_in = timedelta(minutes=settings.access_token_expire_minutes)
    payload = {"sub": str(user_id), "iat": now, "exp": now + expires_in}
    return jwt.encode(payload, settings.secret_key.get_secret_value(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> uuid.UUID:
    """Check the signature and the expiry time, and return the user id from the token.

    Raise InvalidAccessTokenError when the token cannot be trusted.
    """
    try:
        payload = jwt.decode(
            token,
            get_settings().secret_key.get_secret_value(),
            algorithms=[ALGORITHM],  # Never accept the algorithm that the token asks for.
            options={"require": ["sub", "exp"]},
        )
        return uuid.UUID(payload["sub"])
    except (jwt.InvalidTokenError, ValueError) as error:
        raise InvalidAccessTokenError("Invalid or expired access token") from error
