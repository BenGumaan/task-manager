"""HTTP routes for registration and login."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

from app.core.security import create_access_token
from app.db.session import DbSession
from app.models.user import User
from app.schemas.user import Token, UserCreate, UserRead
from app.services import users as user_service
from app.services.login_attempts import TooManyLoginAttemptsError
from app.services.users import EmailAlreadyRegisteredError, InvalidCredentialsError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: DbSession) -> User:
    """Create an account. The response never contains the password hash."""
    try:
        return user_service.register_user(db, data)
    except EmailAlreadyRegisteredError as error:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(error)) from None


@router.post(
    "/login",
    response_model=Token,
    responses={status.HTTP_429_TOO_MANY_REQUESTS: {"description": "Too many failed logins"}},
)
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], db: DbSession) -> Token:
    """Check email and password, and return an access token.

    OAuth2 sends a form, not JSON, and calls the field `username`. We put the email in it.
    """
    try:
        user = user_service.authenticate_user(db, form.username, form.password)
    except TooManyLoginAttemptsError as error:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(error),
            headers={"Retry-After": str(error.retry_after)},
        ) from None
    except InvalidCredentialsError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    return Token(access_token=create_access_token(user.id))
