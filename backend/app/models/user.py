"""The User model: the `users` table in PostgreSQL."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base

EMAIL_MAX_LENGTH = 254  # The longest email address that can receive mail.


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    # Always stored in lowercase (see UserCreate), so unique also covers "Ali@..." and "ali@...".
    email: Mapped[str] = mapped_column(String(EMAIL_MAX_LENGTH), unique=True)
    # The Argon2 hash. The real password is never stored.
    hashed_password: Mapped[str] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    # Only for the temporary accounts of the public demo (see app/services/demo.py).
    demo_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    def __repr__(self) -> str:
        """Only the id: no email or password hash in the logs."""
        return f"<User id={self.id}>"
