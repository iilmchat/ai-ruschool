"""LLM-роутер: выбор провайдера, fallback, circuit breaker и квоты (S-20a).

Порядок: enabled-провайдеры, task-фильтр (hint → локальные, review → сильные),
priority; circuit breaker в Redis; месячная квота (llm_usage vs лимиты).
После успешного вызова пишется дневной usage. Промпты/ключи не логируются.
"""

import logging
import uuid
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from typing import Final

import httpx
from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, settings
from app.crypto import KeyCipher, KeyDecryptionError
from domains.admin.models import LlmProvider, LlmUsage
from domains.llm.adapters import build_adapter
from domains.llm.models import (
    LLMRequest,
    LLMResponse,
    NoProviderAvailable,
    ProviderAuthError,
    ProviderHTTPError,
    ProviderTimeout,
    QuotaExceeded,
)

logger = logging.getLogger(__name__)

_LOCAL_KINDS: Final[frozenset[str]] = frozenset({"ollama", "lmstudio"})
_STRONG_KINDS: Final[frozenset[str]] = frozenset(
    {"openai", "yandexgpt", "gigachat"}
)


class LLMGateway:
    """Ядро шлюза: один запрос → лучший доступный провайдер."""

    def __init__(
        self,
        session: AsyncSession,
        redis: Redis,
        cipher: KeyCipher,
        *,
        config: Settings | None = None,
        http_client: httpx.AsyncClient | None = None,
    ) -> None:
        self.session = session
        self.redis = redis
        self.cipher = cipher
        self.config = config or settings
        self.http_client = http_client

    def _rank(self, provider: LlmProvider, task: str) -> tuple[int, int, str]:
        if task == "hint":
            return (0 if provider.kind in _LOCAL_KINDS else 1,
                    provider.priority, provider.name)
        if task == "review":
            return (0 if provider.kind in _STRONG_KINDS else 1,
                    provider.priority, provider.name)
        return (0, provider.priority, provider.name)

    @staticmethod
    def _day() -> date:
        return datetime.now(UTC).date()

    @staticmethod
    def _month_start() -> date:
        return datetime.now(UTC).date().replace(day=1)

    def _fail_key(self, provider_id: uuid.UUID) -> str:
        return f"ruschool:llm:circuit:fail:{provider_id}"

    def _open_key(self, provider_id: uuid.UUID) -> str:
        return f"ruschool:llm:circuit:open:{provider_id}"

    async def _circuit_open(self, provider_id: uuid.UUID) -> bool:
        return bool(await self.redis.exists(self._open_key(provider_id)))

    async def _record_failure(self, provider: LlmProvider) -> None:
        key = self._fail_key(provider.id)
        count = await self.redis.incr(key)
        if count == 1:
            await self.redis.expire(key, self.config.llm_circuit_window_s)
        if count >= self.config.llm_circuit_fail_threshold:
            await self.redis.set(
                self._open_key(provider.id), "1",
                ex=self.config.llm_circuit_open_s,
            )
            await self.redis.delete(key)
            logger.warning(
                "LLM circuit open provider=%s kind=%s",
                provider.name,
                provider.kind,
            )

    async def _record_success(self, provider: LlmProvider) -> None:
        await self.redis.delete(self._fail_key(provider.id))
        await self.redis.delete(self._open_key(provider.id))

    async def _month_usage(
        self,
    ) -> dict[uuid.UUID, tuple[int, float]]:
        rows = (
            await self.session.execute(
                select(
                    LlmUsage.provider_id,
                    func.coalesce(
                        func.sum(LlmUsage.tokens_in + LlmUsage.tokens_out), 0
                    ),
                    func.coalesce(func.sum(LlmUsage.cost_rub), 0),
                )
                .where(LlmUsage.day >= self._month_start())
                .group_by(LlmUsage.provider_id)
            )
        ).all()
        return {
            provider_id: (int(tokens), float(cost))
            for provider_id, tokens, cost in rows
        }

    def _limits(self, provider: LlmProvider) -> tuple[float, int]:
        budget = (
            float(provider.monthly_budget_rub)
            if provider.monthly_budget_rub is not None
            else self.config.llm_monthly_budget_rub
        )
        tokens = (
            provider.monthly_token_limit
            if provider.monthly_token_limit is not None
            else self.config.llm_monthly_token_limit
        )
        return budget, tokens

    def _provider_rate(
        self,
        provider: LlmProvider,
        keys: tuple[str, ...],
        fallback: float,
    ) -> Decimal:
        """Цена за 1K токенов: extra провайдера, иначе env-настройка."""
        extra = provider.extra or {}
        for key in keys:
            raw = extra.get(key)
            if raw is None:
                continue
            try:
                return Decimal(str(raw))
            except (InvalidOperation, TypeError, ValueError):
                continue
        return Decimal(str(fallback))

    def _cost(
        self, provider: LlmProvider, tokens_in: int, tokens_out: int
    ) -> float:
        """Точная стоимость: prompt/completion отдельно, 4 знака."""
        input_rate = self._provider_rate(
            provider,
            (
                "inputCostPer1kRub",
                "promptCostPer1kRub",
                "input_cost_per_1k_rub",
                "prompt_cost_per_1k_rub",
            ),
            self.config.llm_input_cost_per_1k_rub,
        )
        output_rate = self._provider_rate(
            provider,
            (
                "outputCostPer1kRub",
                "completionCostPer1kRub",
                "output_cost_per_1k_rub",
                "completion_cost_per_1k_rub",
            ),
            self.config.llm_output_cost_per_1k_rub,
        )
        cost = (
            Decimal(tokens_in) * input_rate
            + Decimal(tokens_out) * output_rate
        ) / Decimal(1000)
        return float(cost.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP))

    async def _record_usage(
        self, provider: LlmProvider, response: LLMResponse
    ) -> None:
        statement = (
            insert(LlmUsage)
            .values(
                provider_id=provider.id,
                day=self._day(),
                tokens_in=response.tokens_in,
                tokens_out=response.tokens_out,
                cost_rub=Decimal(str(response.cost_rub)),
                calls=1,
            )
            .on_conflict_do_update(
                index_elements=[LlmUsage.provider_id, LlmUsage.day],
                set_={
                    "tokens_in": LlmUsage.tokens_in + response.tokens_in,
                    "tokens_out": LlmUsage.tokens_out + response.tokens_out,
                    "cost_rub": LlmUsage.cost_rub
                    + Decimal(str(response.cost_rub)),
                    "calls": LlmUsage.calls + 1,
                },
            )
        )
        await self.session.execute(statement)
        await self.session.flush()

    async def _providers(self) -> list[LlmProvider]:
        rows = (
            await self.session.execute(
                select(LlmProvider).where(LlmProvider.enabled.is_(True))
            )
        ).scalars()
        return list(rows)

    async def complete(self, request: LLMRequest) -> LLMResponse:
        """Выполнить запрос через первый доступный провайдер."""
        providers = sorted(
            await self._providers(),
            key=lambda provider: self._rank(provider, request.task),
        )
        usage = await self._month_usage()
        quota_limited = False
        client = self.http_client or httpx.AsyncClient(
            timeout=self.config.llm_timeout_s
        )
        own_client = self.http_client is None
        try:
            for provider in providers:
                budget, token_limit = self._limits(provider)
                used_tokens, used_cost = usage.get(provider.id, (0, 0.0))
                if used_tokens >= token_limit or used_cost >= budget:
                    quota_limited = True
                    continue
                if await self._circuit_open(provider.id):
                    continue
                api_key: str | None = None
                if provider.api_key_enc:
                    try:
                        api_key = self.cipher.decrypt(provider.api_key_enc)
                    except KeyDecryptionError:
                        logger.warning(
                            "LLM provider key undecryptable provider=%s",
                            provider.name,
                        )
                        continue
                adapter = build_adapter(
                    provider, api_key, client, self.config
                )
                try:
                    response = await adapter.complete(request)
                except (ProviderAuthError, ProviderHTTPError, ProviderTimeout) as exc:
                    await self._record_failure(provider)
                    logger.warning(
                        "LLM provider failed provider=%s kind=%s error=%s",
                        provider.name,
                        provider.kind,
                        type(exc).__name__,
                    )
                    continue
                cost = self._cost(
                    provider, response.tokens_in, response.tokens_out
                )
                response = response.model_copy(update={"cost_rub": cost})
                await self._record_usage(provider, response)
                await self._record_success(provider)
                logger.info(
                    "LLM call ok provider=%s model=%s tokens_in=%d "
                    "tokens_out=%d latency_ms=%d",
                    response.provider,
                    response.model,
                    response.tokens_in,
                    response.tokens_out,
                    response.latency_ms,
                )
                return response
        finally:
            if own_client:
                await client.aclose()

        if quota_limited:
            raise QuotaExceeded("Месячная квота LLM-провайдеров исчерпана")
        raise NoProviderAvailable("Нет доступных LLM-провайдеров")
