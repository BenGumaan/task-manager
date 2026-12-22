"""Pydantic schemas for users and login."""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, EmailStr, Field, SecretStr

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128  # Hashing a very long password costs a lot of CPU time.

# "Ali@Example.com" and "ali@example.com" are the same account.
LowercaseEmail = Annotated[EmailStr, AfterValidator(str.lower)]


class UserCreate(BaseModel):
    """Request body for registration."""

    model_config = ConfigDict(extra="forbid")

    email: LowercaseEmail
    # SecretStr hides the value in logs. Spaces are allowed and are not stripped.
    password: SecretStr = Field(min_length=PASSWORD_MIN_LENGTH, max_length=PASSWORD_MAX_LENGTH)


class UserRead(BaseModel):
    """Response body: a user, without the password hash."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: str
    created_at: datetime


class Token(BaseModel):
    """Response body of a successful login (the format that OAuth2 defines)."""

    access_token: str
    token_type: Literal["bearer"] = "bearer"  # noqa: S105 (not a password)
