"""Application settings, loaded from environment variables and the repo-root .env."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

# apps/api/app/config.py -> parents[3] is the repository root.
REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    # Real environment variables take precedence over values in .env.
    # extra="ignore": .env also holds variables for other parts of the system.
    model_config = SettingsConfigDict(
        env_file=REPO_ROOT / ".env", env_file_encoding="utf-8", extra="ignore"
    )

    ENV: Literal["local", "test", "production"] = "local"
    DATABASE_URL: str
    TEST_DATABASE_URL: str | None = None
    PSQL_PATH: str = "psql"


@lru_cache
def get_settings() -> Settings:
    return Settings()
