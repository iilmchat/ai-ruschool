"""DTO и ошибки LLM-шлюза (S-20a, ADR-010).

Промпты и ключи не входят в ``repr``/исключения. ``LLMResponse`` — результат
одного вызова провайдера; маршрутизация/квоты — в ``gateway``.
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class LLMMessage(BaseModel):
    """Сообщение чата: system/user/assistant."""

    model_config = ConfigDict(frozen=True)

    role: Literal["system", "user", "assistant"]
    content: str


class LLMRequest(BaseModel):
    """Запрос к LLM-шлюзу."""

    model_config = ConfigDict(frozen=True)

    messages: list[LLMMessage] = Field(min_length=1)
    task: Literal["hint", "review", "default"] = "default"
    max_tokens: int = Field(default=512, ge=1, le=8192)
    temperature: float = Field(default=0.2, ge=0, le=2)


class LLMResponse(BaseModel):
    """Ответ провайдера и учёт токенов/стоимости/латентности."""

    text: str
    provider: str
    model: str
    tokens_in: int
    tokens_out: int
    cost_rub: float
    latency_ms: int


class LLMError(Exception):
    """Базовая ошибка LLM-шлюза (без секретов/промптов)."""


class ProviderTimeout(LLMError):
    """Провайдер не ответил за timeout."""


class ProviderHTTPError(LLMError):
    """Провайдер вернул HTTP-ошибку."""

    def __init__(self, provider: str, status_code: int) -> None:
        super().__init__(f"LLM provider {provider}: HTTP {status_code}")
        self.provider = provider
        self.status_code = status_code


class ProviderAuthError(LLMError):
    """Ошибка авторизации у провайдера (401/403)."""

    def __init__(self, provider: str) -> None:
        super().__init__(f"LLM provider {provider}: авторизация не удалась")
        self.provider = provider


class QuotaExceeded(LLMError):
    """Месячная квота провайдеров исчерпана (hard-stop)."""


class NoProviderAvailable(LLMError):
    """Нет доступных enabled-провайдеров (без квоты/circuit)."""
