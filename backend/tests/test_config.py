"""Tests for the settings (app/core/config.py)."""

import pytest

from app.core.config import Settings


@pytest.mark.parametrize(
    "url",
    [
        "postgres://user:pass@host/db?sslmode=require",
        "postgresql://user:pass@host/db?sslmode=require",
        "postgresql+psycopg://user:pass@host/db?sslmode=require",
    ],
)
def test_every_postgres_url_uses_psycopg_3(url: str) -> None:
    settings = Settings(database_url=url)

    assert settings.database_url == "postgresql+psycopg://user:pass@host/db?sslmode=require"


def test_the_demo_is_off_by_default() -> None:
    assert Settings.model_fields["demo_mode"].default is False
