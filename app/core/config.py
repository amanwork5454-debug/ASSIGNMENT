from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Photo Manager"
    app_env: str = "dev"
    database_url: str = "sqlite:///./assignment.db"
    redis_url: str = "redis://redis:6379/0"
    celery_task_always_eager: bool = True
    near_duplicate_threshold: int = 8
    local_ingest_max_files: int = 100000

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
