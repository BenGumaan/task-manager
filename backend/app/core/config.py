"""Application settings, read from environment variables and the .env file.

pydantic-settings matches each field to an environment variable with the same name
(not case-sensitive): `database_url` reads DATABASE_URL. Real environment variables win
over values in .env, so CI and Kubernetes can set them without a .env file.
"""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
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

    # Signs the access tokens. Anyone who has this key can log in as any user.
    # SecretStr shows "**********" in logs and errors instead of the real value.
    secret_key: SecretStr = Field(min_length=32)
    access_token_expire_minutes: int = Field(default=30, gt=0)

    # Websites that may call this API from a browser (CORS). Empty = none.
    # In .env this is a JSON list: CORS_ORIGINS=["http://localhost:5173"]
    cors_origins: list[str] = []

    # "json" for programs that collect logs, "text" for people during development.
    log_format: Literal["json", "text"] = "json"

    # For a public website: visitors get a temporary account with one click, and nobody can
    # register or log in. So the website stores no email addresses or passwords of visitors.
    demo_mode: bool = False

    @field_validator("database_url")
    @classmethod
    def use_psycopg(cls, url: str) -> str:
        """Choose the psycopg 3 driver when the URL does not name a driver.

        Hosting companies give a URL that starts with postgresql:// or postgres://. SQLAlchemy
        would then look for psycopg2, which is not installed.
        """
        scheme, separator, rest = url.partition("://")
        if scheme in ("postgresql", "postgres"):
            scheme = "postgresql+psycopg"
        return scheme + separator + rest


@lru_cache
def get_settings() -> Settings:
    """Return the settings. lru_cache reads the environment only once (the first call)."""
    return Settings()
