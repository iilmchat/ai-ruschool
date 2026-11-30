"""Конфигурация приложения из переменных окружения (pydantic-settings).

Секреты — только env/.env, не в git (RULES § 5.4).
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Настройки окружения; значения читаются из env/.env."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    env: str = "development"
    database_url: str = "postgresql+asyncpg://ruschool:ruschool@localhost:5441/ruschool"
    redis_url: str = "redis://localhost:6388/0"
    s3_endpoint: str = "http://localhost:9040"
    s3_bucket: str = "ruschool-submissions"


settings = Settings()
