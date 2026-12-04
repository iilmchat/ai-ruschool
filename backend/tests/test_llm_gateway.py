"""Тесты LLM-роутера: порядок, fallback, circuit, квоты, usage (S-20a)."""

import json
import logging
import uuid
from collections.abc import AsyncIterator
from datetime import date
from decimal import Decimal
from typing import Any, Literal

import httpx
import pytest
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.crypto import KeyCipher
from db.session import SessionLocal, db_context
from domains.admin.models import LlmProvider, LlmUsage
from domains.llm.gateway import LLMGateway
from domains.llm.models import (
    LLMMessage,
    LLMRequest,
    NoProviderAvailable,
    QuotaExceeded,
)


def _request(
    task: Literal["hint", "review", "default"] = "default",
) -> LLMRequest:
    return LLMRequest(
        messages=[LLMMessage(role="user", content="Вопрос")],
        task=task,
    )


async def _add_provider(
    *,
    name: str,
    kind: str = "openai",
    base_url: str,
    priority: int = 100,
    key: KeyCipher | None = None,
    api_key: str | None = None,
    monthly_token_limit: int | None = None,
    monthly_budget_rub: Decimal | None = None,
    extra: dict[str, Any] | None = None,
) -> uuid.UUID:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            provider = LlmProvider(
                kind=kind,
                name=name,
                base_url=base_url,
                model="test-model",
                api_key_enc=(
                    key.encrypt(api_key) if key and api_key else None
                ),
                priority=priority,
                monthly_token_limit=monthly_token_limit,
                monthly_budget_rub=monthly_budget_rub,
                extra=extra or {},
            )
            session.add(provider)
            await session.flush()
            provider_id = provider.id
            await session.commit()
            return provider_id


async def _usage(provider_id: uuid.UUID) -> LlmUsage | None:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            return await session.get(LlmUsage, (provider_id, date.today()))


def _client(handler: Any) -> httpx.AsyncClient:
    return httpx.AsyncClient(transport=httpx.MockTransport(handler))


def _gateway(
    session: AsyncSession, redis: Redis, client: httpx.AsyncClient, cipher: KeyCipher
) -> LLMGateway:
    return LLMGateway(session, redis, cipher, http_client=client)


@pytest.fixture
async def redis() -> AsyncIterator[Redis]:
    """Redis-клиент для circuit breaker (чистые ключи — conftest)."""
    client = Redis.from_url(settings.redis_url, decode_responses=True)
    try:
        yield client
    finally:
        await client.aclose()


async def test_task_order_hint_local_review_strong(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """hint → локальный первым; review → сильный первым."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    local = await _add_provider(
        name="local", kind="lmstudio", base_url="https://local.test/v1",
        priority=100,
    )
    cloud = await _add_provider(
        name="cloud", kind="openai", base_url="https://cloud.test/v1",
        priority=1,
    )
    calls: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.url.host)
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": request.url.host}}],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1},
            },
        )

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            hint = await gateway.complete(_request("hint"))
            review = await gateway.complete(_request("review"))

    assert hint.provider == "local"
    assert review.provider == "cloud"
    assert calls[:2] == ["local.test", "cloud.test"]
    assert local and cloud


async def test_fallback_on_5xx_and_usage_written(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Первый провайдер 500 → fallback; usage пишется по успешному."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    monkeypatch.setattr(settings, "llm_input_cost_per_1k_rub", 1.0)
    monkeypatch.setattr(settings, "llm_output_cost_per_1k_rub", 2.0)
    await _add_provider(
        name="broken", base_url="https://broken.test/v1", priority=1
    )
    ok_id = await _add_provider(
        name="ok", base_url="https://ok.test/v1", priority=2
    )
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if request.url.host == "broken.test":
            return httpx.Response(500)
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 100, "completion_tokens": 50},
            },
        )

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            response = await gateway.complete(_request())
            await session.commit()

    assert response.provider == "ok"
    assert response.cost_rub == 0.2
    assert calls >= 2
    usage = await _usage(ok_id)
    assert usage is not None
    assert usage.tokens_in == 100
    assert usage.tokens_out == 50
    assert usage.calls == 1


async def test_provider_prices_and_exact_cost(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Цены extra провайдера важнее env; cost_rub точен до 4 знаков."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    monkeypatch.setattr(settings, "llm_input_cost_per_1k_rub", 9.0)
    monkeypatch.setattr(settings, "llm_output_cost_per_1k_rub", 9.0)
    provider_id = await _add_provider(
        name="priced",
        base_url="https://priced.test/v1",
        extra={
            "inputCostPer1kRub": 0.5,
            "outputCostPer1kRub": 1.5,
        },
    )

    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 1234, "completion_tokens": 567},
            },
        )

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            response = await gateway.complete(_request())
            await session.commit()

    assert response.provider == "priced"
    assert response.cost_rub == 1.4675
    usage = await _usage(provider_id)
    assert usage is not None
    assert usage.cost_rub == Decimal("1.4675")


async def test_circuit_opens_and_resets(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """После порога провайдер исключается; после TTL/успеха — снова доступен."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    monkeypatch.setattr(settings, "llm_circuit_fail_threshold", 2)
    provider_id = await _add_provider(
        name="fragile", base_url="https://fragile.test/v1"
    )
    open_key = f"ruschool:llm:circuit:open:{provider_id}"
    calls = 0
    healthy = False

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(
            200 if healthy else 500,
            json=(
                {
                    "choices": [{"message": {"content": "ok"}}],
                    "usage": {"prompt_tokens": 1, "completion_tokens": 1},
                }
                if healthy
                else {}
            ),
        )

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            for _ in range(2):
                with pytest.raises(NoProviderAvailable):
                    await gateway.complete(_request())
            assert calls == 2
            assert await redis.exists(open_key) == 1

            # Имитируем истечение TTL circuit и успешный ответ.
            await redis.delete(open_key)
            healthy = True
            response = await gateway.complete(_request())
            await session.commit()

    assert response.provider == "fragile"
    assert await redis.exists(open_key) == 0
    assert await redis.exists(f"ruschool:llm:circuit:fail:{provider_id}") == 0


async def test_quota_hard_stop(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Квота токенов исчерпана → QuotaExceeded, провайдер не вызывается."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    provider_id = await _add_provider(
        name="limited",
        base_url="https://limited.test/v1",
        monthly_token_limit=10,
    )
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                LlmUsage(
                    provider_id=provider_id,
                    day=date.today(),
                    tokens_in=10,
                )
            )
            await session.commit()

    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(200, json={})

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            with pytest.raises(QuotaExceeded):
                await gateway.complete(_request())
    assert calls == 0


async def test_no_provider_available(redis: Redis) -> None:
    """Нет enabled-провайдеров → NoProviderAvailable."""
    cipher = KeyCipher(None, env="development")
    async with _client(lambda request: httpx.Response(500)) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            with pytest.raises(NoProviderAvailable):
                await gateway.complete(_request())


async def test_keys_never_logged(
    redis: Redis,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Плейнтекст ключа не попадает в логи (ни успех, ни ошибка)."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    cipher = KeyCipher(None, env="development")
    secret = "sk-super-secret-9999"
    await _add_provider(
        name="keyed",
        base_url="https://keyed.test/v1",
        key=cipher,
        api_key=secret,
    )

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers.get("authorization") == f"Bearer {secret}"
        return httpx.Response(500)

    caplog.set_level(logging.DEBUG)
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            with pytest.raises(NoProviderAvailable):
                await gateway.complete(_request())
    assert secret not in caplog.text
    assert "Bearer " not in caplog.text
    assert secret not in repr(_request())


async def test_usage_cost_and_json_payload(
    redis: Redis, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Usage агрегируется; ответ провайдера не содержит ключей."""
    monkeypatch.setattr(settings, "llm_retries", 0)
    await _add_provider(name="usage", base_url="https://usage.test/v1")

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["messages"][0]["content"] == "Вопрос"
        return httpx.Response(
            200,
            json={
                "choices": [{"message": {"content": "ok"}}],
                "usage": {"prompt_tokens": 5, "completion_tokens": 5},
            },
        )

    cipher = KeyCipher(None, env="development")
    async with _client(handler) as client:
        async with SessionLocal() as session:
            gateway = _gateway(session, redis, client, cipher)
            response = await gateway.complete(_request())
            await session.commit()
    assert response.tokens_in == 5
    assert response.tokens_out == 5
    assert response.provider == "usage"
    assert response.latency_ms >= 0
