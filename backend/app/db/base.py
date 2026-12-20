"""The base class for all SQLAlchemy models."""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Give every constraint and index a predictable name. Without this, PostgreSQL makes up
# names, and Alembic cannot reliably find them later to change or drop them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Every model inherits from this class. Base.metadata then knows all tables."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)
