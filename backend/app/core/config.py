"""Application settings, read from environment variables and the .env file.

pydantic-settings matches each field to an environment variable with the same name
(not case-sensitive): `database_url` reads DATABASE_URL. Real environment variables win
over values in .env, so CI and Kubernetes can set them without a .env file.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# The .env file lives in the repository root, next to compose.yaml:
# backend/app/core/config.py -> parents[3] is the repository root.
ENV_FILE = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",  # .env also has POSTGRES_* variables for Compose; ignore them here.
    )

    # Required: the app does not start without it, and the error names the missing field.
    database_url: str
    # Only the tests use this one.
    test_database_url: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Return the settings. lru_cache reads the environment only once (the first call)."""
    return Settings()
