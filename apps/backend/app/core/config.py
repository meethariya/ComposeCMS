import os
from pathlib import Path
from typing import Literal

from pydantic import Field, PostgresDsn, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["test", "dev", "prod"]


def _environment_from_env_file() -> Environment:
    env_file = Path(os.getenv("ENV_FILE", ".env")).name.lower()

    if env_file == ".env.test":
        return "test"
    if env_file in {".env.prod", ".env.production"}:
        return "prod"
    return "dev"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=os.getenv("ENV_FILE", ".env"),
        env_file_encoding="utf-8",
        populate_by_name=True,
    )
    environment: Environment = Field(default_factory=_environment_from_env_file)
    is_seeder: bool = False

    database_url: PostgresDsn
    edge_database_url: PostgresDsn

    cloudinary_url: str
    cloudinary_cloud_name: str
    cloudinary_api_key: str
    cloudinary_api_secret: str

    publish_worker_count: int
    publish_worker_poll_interval: float
    publish_worker_stale_after: float

    publish_cursor_secret: SecretStr

    composecms_secret_pepper: SecretStr
    editing_secret: SecretStr


settings = Settings()  # pyright: ignore[reportCallIssue]
