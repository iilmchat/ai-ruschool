"""ORM-модели LLM-провайдеров и использования (S-19a, ADR-014).

Ключ провайдера хранится только в ``api_key_enc`` (Fernet); API отдаёт маску.
``llm_usage`` — дневные счётчики токенов/стоимости/вызовов для FinOps-квот.
"""

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

PROVIDER_KINDS = ("openai", "ollama", "lmstudio", "yandexgpt", "gigachat")


class LlmProvider(Base):
    """LLM-провайдер: конфигурация маршрута и write-only ключ."""

    __tablename__ = "llm_providers"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    base_url: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(Text, nullable=False)
    api_key_enc: Mapped[str | None] = mapped_column(Text)
    enabled: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    priority: Mapped[int] = mapped_column(Integer, nullable=False, default=100)
    monthly_budget_rub: Mapped[Decimal | None] = mapped_column(Numeric(12, 2))
    monthly_token_limit: Mapped[int | None] = mapped_column(BigInteger)
    extra: Mapped[dict[str, Any]] = mapped_column(
        JSONB, nullable=False, default=dict, server_default="'{}'::jsonb"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    __table_args__ = (
        CheckConstraint(
            "kind IN ('openai', 'ollama', 'lmstudio', 'yandexgpt', 'gigachat')",
            name="ck_llm_providers_kind",
        ),
        CheckConstraint("priority >= 0", name="ck_llm_providers_priority"),
        CheckConstraint(
            "monthly_budget_rub IS NULL OR monthly_budget_rub >= 0",
            name="ck_llm_providers_budget",
        ),
        CheckConstraint(
            "monthly_token_limit IS NULL OR monthly_token_limit >= 0",
            name="ck_llm_providers_token_limit",
        ),
        Index("ix_llm_providers_enabled_priority", "enabled", "priority"),
        Index("ix_llm_providers_kind", "kind"),
    )


class LlmUsage(Base):
    """Дневное использование провайдера (токены, стоимость, вызовы)."""

    __tablename__ = "llm_usage"

    provider_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("llm_providers.id", ondelete="CASCADE"),
        primary_key=True,
    )
    day: Mapped[date] = mapped_column(Date, primary_key=True)
    tokens_in: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0
    )
    tokens_out: Mapped[int] = mapped_column(
        BigInteger, nullable=False, default=0
    )
    cost_rub: Mapped[Decimal] = mapped_column(
        Numeric(12, 4), nullable=False, default=Decimal("0")
    )
    calls: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    __table_args__ = (
        CheckConstraint("tokens_in >= 0", name="ck_llm_usage_tokens_in"),
        CheckConstraint("tokens_out >= 0", name="ck_llm_usage_tokens_out"),
        CheckConstraint("cost_rub >= 0", name="ck_llm_usage_cost"),
        CheckConstraint("calls >= 0", name="ck_llm_usage_calls"),
        Index("ix_llm_usage_day", "day"),
    )
