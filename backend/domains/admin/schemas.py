"""DTO админки (S-19a, ADR-014): пользователи, классы, провайдеры, квоты."""

from datetime import datetime
from typing import Any, Literal

from pydantic import Field

from app.base import CamelModel

Role = Literal["student", "teacher", "parent", "admin", "auditor"]
ProviderKind = Literal["openai", "ollama", "lmstudio", "yandexgpt", "gigachat"]


class AdminUserOut(CamelModel):
    """Пользователь в админке (без password_hash)."""

    id: str
    role: str
    display_name: str
    email: str | None
    login: str | None
    is_active: bool
    created_at: datetime


class AdminUserUpdateIn(CamelModel):
    """Изменение роли/активности; отсутствующие поля не меняются."""

    role: Role | None = None
    is_active: bool | None = None


class AdminUserListOut(CamelModel):
    """Список пользователей с пагинацией."""

    items: list[AdminUserOut]
    total: int
    limit: int
    offset: int


class AdminClassOut(CamelModel):
    """Класс без ПДн учеников — только агрегаты."""

    id: str
    name: str
    grade: int
    owner_teacher_id: str
    member_count: int


class AdminClassListOut(CamelModel):
    """Список классов."""

    items: list[AdminClassOut]
    total: int


class ProviderCreateIn(CamelModel):
    """Создание LLM-провайдера; apiKey — write-only."""

    kind: str = Field(min_length=2, max_length=32)
    name: str = Field(min_length=2, max_length=120)
    base_url: str = Field(min_length=1, max_length=500)
    model: str = Field(min_length=1, max_length=120)
    api_key: str | None = Field(default=None, max_length=512)
    enabled: bool = True
    priority: int = Field(default=100, ge=0, le=10_000)
    monthly_budget_rub: float | None = Field(default=None, ge=0)
    monthly_token_limit: int | None = Field(default=None, ge=0)
    extra: dict[str, Any] = Field(default_factory=dict)


class ProviderUpdateIn(CamelModel):
    """Обновление провайдера; apiKey отсутствует — ключ не меняется."""

    kind: str | None = Field(default=None, min_length=2, max_length=32)
    name: str | None = Field(default=None, min_length=2, max_length=120)
    base_url: str | None = Field(default=None, min_length=1, max_length=500)
    model: str | None = Field(default=None, min_length=1, max_length=120)
    api_key: str | None = Field(default=None, max_length=512)
    enabled: bool | None = None
    priority: int | None = Field(default=None, ge=0, le=10_000)
    monthly_budget_rub: float | None = Field(default=None, ge=0)
    monthly_token_limit: int | None = Field(default=None, ge=0)
    extra: dict[str, Any] | None = None


class ProviderOut(CamelModel):
    """Провайдер; ключ только в маске ``sk-***last4``."""

    id: str
    kind: str
    name: str
    base_url: str
    model: str
    api_key_masked: str | None
    enabled: bool
    priority: int
    monthly_budget_rub: float | None
    monthly_token_limit: int | None
    extra: dict[str, Any]
    created_at: datetime
    updated_at: datetime


class ProviderListOut(CamelModel):
    """Список провайдеров."""

    items: list[ProviderOut]
    total: int


class QuotaUpdateIn(CamelModel):
    """Переопределение месячных лимитов провайдера (null = сброс)."""

    monthly_budget_rub: float | None = Field(default=None, ge=0)
    monthly_token_limit: int | None = Field(default=None, ge=0)


class QuotaOut(CamelModel):
    """FinOps-сводка провайдера за текущий месяц."""

    provider_id: str
    provider_name: str
    tokens_in: int
    tokens_out: int
    tokens_total: int
    cost_rub: float
    calls: int
    budget_limit_rub: float
    budget_remaining_rub: float
    token_limit: int
    tokens_remaining: int
    over_budget: bool
    budget_warning: bool


class QuotaListOut(CamelModel):
    """Квоты по всем провайдерам."""

    items: list[QuotaOut]
    total: int
    period_start: str


class AuditOut(CamelModel):
    """Запись аудита; meta без ПДн/секретов."""

    id: str
    actor_id: str | None
    action: str
    target: str | None
    at: datetime
    meta: dict[str, Any]


class AuditListOut(CamelModel):
    """Список аудита с пагинацией."""

    items: list[AuditOut]
    total: int
    limit: int
    offset: int
