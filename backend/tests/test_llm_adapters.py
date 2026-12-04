"""Тесты HTTP-адаптеров LLM без сети (httpx.MockTransport, S-20a)."""

import json
from typing import Any

import httpx
import pytest

from app.config import settings
from domains.admin.models import LlmProvider
from domains.llm.adapters import (
    _GIGACHAT_TOKENS,
    GigaChatAdapter,
    OpenAICompatAdapter,
    YandexGPTAdapter,
)
from domains.llm.models import (
    LLMMessage,
    LLMRequest,
    ProviderAuthError,
    ProviderHTTPError,
    ProviderTimeout,
)


def _provider(
    kind: str = "openai",
    *,
    base_url: str = "https://api.test/v1",
    model: str = "test-model",
    extra: dict[str, Any] | None = None,
) -> LlmProvider:
    return LlmProvider(
        kind=kind,
        name=f"{kind}-test",
        base_url=base_url,
        model=model,
        extra=extra or {},
    )


def _request() -> LLMRequest:
    return LLMRequest(
        messages=[LLMMessage(role="user", content="Привет")],
        task="hint",
        max_tokens=64,
        temperature=0.1,
    )


def _openai_response(text: str = "ответ") -> dict[str, Any]:
    return {
        "choices": [{"message": {"content": text}}],
        "usage": {"prompt_tokens": 3, "completion_tokens": 2},
    }


async def test_openai_compat_success_headers_and_usage() -> None:
    """OpenAI-compatible: Bearer, /chat/completions, usage."""
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("authorization")
        seen["body"] = json.loads(request.content)
        return httpx.Response(200, json=_openai_response())

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        adapter = OpenAICompatAdapter(
            _provider(), "sk-secret", client, settings
        )
        response = await adapter.complete(_request())

    assert response.text == "ответ"
    assert response.tokens_in == 3
    assert response.tokens_out == 2
    assert seen["url"] == "https://api.test/v1/chat/completions"
    assert seen["auth"] == "Bearer sk-secret"
    assert seen["body"]["model"] == "test-model"


async def test_openai_compat_retries_5xx_then_success() -> None:
    """5xx повторяется (LLM_RETRIES), затем успех."""
    calls = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        if calls == 1:
            return httpx.Response(503)
        return httpx.Response(200, json=_openai_response())

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        adapter = OpenAICompatAdapter(_provider(), None, client, settings)
        response = await adapter.complete(_request())
    assert response.text == "ответ"
    assert calls == 2


async def test_openai_compat_timeout_and_auth_errors() -> None:
    """Timeout → ProviderTimeout; 401 → ProviderAuthError без ретраев."""
    def timeout_handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timeout", request=request)

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(timeout_handler)
    ) as client:
        adapter = OpenAICompatAdapter(_provider(), None, client, settings)
        with pytest.raises(ProviderTimeout):
            await adapter.complete(_request())

    calls = 0

    def auth_handler(request: httpx.Request) -> httpx.Response:
        nonlocal calls
        calls += 1
        return httpx.Response(401)

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(auth_handler)
    ) as client:
        adapter = OpenAICompatAdapter(_provider(), "bad-key", client, settings)
        with pytest.raises(ProviderAuthError):
            await adapter.complete(_request())
    assert calls == 1


async def test_openai_compat_http_error() -> None:
    """Прочие 4xx → ProviderHTTPError."""
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(422, json={"error": "bad"})
        )
    ) as client:
        adapter = OpenAICompatAdapter(_provider(), None, client, settings)
        with pytest.raises(ProviderHTTPError):
            await adapter.complete(_request())


async def test_yandexgpt_success_and_missing_folder() -> None:
    """YandexGPT: Api-Key, modelUri/folder_id, usage."""
    seen: dict[str, Any] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["url"] = str(request.url)
        seen["auth"] = request.headers.get("authorization")
        seen["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "result": {
                    "alternatives": [{"message": {"text": "яндекс"}}]
                },
                "usage": {
                    "inputTextTokens": 4,
                    "completionTokens": 1,
                },
            },
        )

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        adapter = YandexGPTAdapter(
            _provider("yandexgpt", extra={"folder_id": "fld-1"}),
            "secret-key",
            client,
            settings,
        )
        response = await adapter.complete(_request())

    assert response.text == "яндекс"
    assert seen["url"].endswith("/foundationModels/v1/completion")
    assert seen["auth"] == "Api-Key secret-key"
    assert seen["body"]["modelUri"] == "gpt://fld-1/test-model"

    async with httpx.AsyncClient(transport=transport) as client:
        adapter = YandexGPTAdapter(
            _provider("yandexgpt"), "secret-key", client, settings
        )
        with pytest.raises(ProviderHTTPError):
            await adapter.complete(_request())


async def test_gigachat_oauth_cached_and_chat() -> None:
    """GigaChat: OAuth-токен кэшируется, чат использует Bearer."""
    _GIGACHAT_TOKENS.clear()
    counts = {"oauth": 0, "chat": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/api/v2/oauth"):
            counts["oauth"] += 1
            return httpx.Response(
                200,
                json={"access_token": "gc-token", "expires_in": 3600},
            )
        counts["chat"] += 1
        assert request.headers.get("authorization") == "Bearer gc-token"
        return httpx.Response(200, json=_openai_response("гига"))

    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        adapter = GigaChatAdapter(
            _provider("gigachat", base_url="https://giga.test"),
            "client-id:client-secret",
            client,
            settings,
        )
        first = await adapter.complete(_request())
        second = await adapter.complete(_request())

    assert first.text == second.text == "гига"
    assert counts == {"oauth": 1, "chat": 2}
    _GIGACHAT_TOKENS.clear()
