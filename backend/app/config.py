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
    s3_public_endpoint: str | None = None
    s3_bucket: str = "ruschool-submissions"
    s3_region: str = "ru-central-1"
    s3_access_key: str = "minioadmin"
    s3_secret_key: str = "minioadmin"
    s3_force_path_style: bool = True
    storage_backend: str = "s3"

    # --- Загрузки решений (S-06) ---
    upload_max_size_mb: int = 10
    upload_allowed_mime: str = (
        "image/jpeg,image/png,image/webp,application/pdf"
    )
    signed_url_ttl_s: int = 300
    max_submissions_per_exercise: int = 3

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

    # --- Rate-limit и lockout (S-11b; дефолты = S-04) ---
    ratelimit_auth_fail_threshold: int = 5
    ratelimit_auth_fail_window_s: int = 60
    ratelimit_auth_lockout_s: int = 600
    ratelimit_auth_ip_fail_threshold: int = 50
    ratelimit_auth_ip_fail_window_s: int = 60
    ratelimit_auth_ip_lockout_s: int = 60
    ratelimit_register_limit: int = 10
    ratelimit_register_window_s: int = 60
    ratelimit_submission_limit: int = 10
    ratelimit_submission_window_s: int = 60
    ratelimit_admin_limit: int = 120
    ratelimit_admin_window_s: int = 60

    # --- LLM-провайдеры и квоты (S-19a, ADR-014) ---
    llm_kek: str | None = None
    llm_monthly_budget_rub: float = 10_000.0
    llm_monthly_token_limit: int = 10_000_000
    llm_timeout_s: float = 20.0
    llm_retries: int = 2
    llm_circuit_fail_threshold: int = 3
    llm_circuit_window_s: int = 60
    llm_circuit_open_s: int = 60
    llm_input_cost_per_1k_rub: float = 0.0
    llm_output_cost_per_1k_rub: float = 0.0

    # --- AI hint (S-20b, ADR-011) ---
    ratelimit_ai_hint_student_limit: int = 10
    ratelimit_ai_hint_student_window_s: int = 60
    ratelimit_ai_hint_attempt_limit: int = 20
    ratelimit_ai_hint_attempt_window_s: int = 60
    ai_hint_max_per_exercise: int = 3
    ratelimit_ai_review_teacher_limit: int = 20
    ratelimit_ai_review_teacher_window_s: int = 60
    ai_review_low_effort_bytes: int = 10_000
    ai_review_fast_submission_s: int = 30
    ai_review_history_limit: int = 20

    # --- Sandbox исполнения кода (S-25, ADR-016) ---
    sandbox_url: str = "http://sandbox:8000"
    sandbox_timeout_s: float = 8.0
    sandbox_max_code_bytes: int = 20 * 1024
    ratelimit_sandbox_student_limit: int = 10
    ratelimit_sandbox_student_window_s: int = 60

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
