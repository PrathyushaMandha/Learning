from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="",
        extra="ignore",
    )

    app_name: str = "Student Management API"
    database_url: str = "sqlite+aiosqlite:///./students.db"
    teacher_token: str = "teacher-token"
    admin_token: str = "admin-token"
    debug: bool = False


@lru_cache
def get_settings() -> Settings:
    return Settings()
