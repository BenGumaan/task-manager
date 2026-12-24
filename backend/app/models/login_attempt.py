"""The LoginAttempt model: the `login_attempts` table in PostgreSQL."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class LoginAttempt(Base):
    """One login that failed, or that is being checked right now. Old rows are deleted."""

    __tablename__ = "login_attempts"
    __table_args__ = (Index("ix_login_attempts_email_hash_created_at", "email_hash", "created_at"),)

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, server_default=text("uuidv7()"))
    # Only a hash: people sometimes type their password in the email field by mistake.
    email_hash: Mapped[str] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
