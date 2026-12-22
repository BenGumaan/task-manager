"""Dependencies that several routes share."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.core.security import InvalidAccessTokenError, decode_access_token
from app.db.session import DbSession
from app.models.user import User

# Reads the token from the header `Authorization: Bearer <token>`. If the header is missing,
# FastAPI answers with 401 before get_current_user runs.
# tokenUrl tells the /docs page where to log in (this adds the "Authorize" button).
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: DbSession) -> User:
    """Return the logged-in user, or answer with 401."""
    # One error for every problem, so the answer does not say what exactly is wrong.
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        user_id = decode_access_token(token)
    except InvalidAccessTokenError:
        raise unauthorized from None

    # The token can still be valid after the account was deleted, so check the database.
    user = db.get(User, user_id)
    if user is None:
        raise unauthorized
    return user


# Use it in a route like this: `def my_route(current_user: CurrentUser)`.
CurrentUser = Annotated[User, Depends(get_current_user)]
