"""Конфигурация приложения из переменных окружения (pydantic-settings).

Секреты — только env/.env, не в git (RULES § 5.4). Значения по умолчанию
безопасны для локальной разработки; в production JWT-секрет обязателен.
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

    # --- Auth (ADR-005) ---
    jwt_secret: str = "dev-insecure-change-me"
    jwt_algorithm: str = "HS256"
    jwt_access_ttl_min: int = 15
    jwt_refresh_ttl_days: int = 30
    refresh_cookie_name: str = "refresh_token"
    refresh_cookie_path: str = "/api/v1/auth"
    argon2_time_cost: int = 3
    argon2_memory_cost: int = 65536
    argon2_parallelism: int = 4

    # --- Parental consent ---
    consent_policy_version: str = "2026-12-01"
    consent_ttl_days: int = 7

    # --- Демо-аккаунты (только dev, db.seeds) ---
    seed_admin_password: str | None = None
    seed_teacher_password: str | None = None
    seed_parent_password: str | None = None
    seed_student_password: str | None = None
    seed_class_invite_code: str = "DEMO2026"


settings = Settings()
