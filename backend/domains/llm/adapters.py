"""HTTP-адаптеры LLM-провайдеров без SDK (S-20a, ADR-010).

Промпты/ключи не логируются; ошибки содержат только имя провайдера и статус.
Ретраи (``LLM_RETRIES``) выполняются только на timeout/5xx; 401/403 — сразу
``ProviderAuthError``.
"""

import asyncio
import base64
import time
from typing import Any

import httpx

from app.config import Settings, settings
from domains.admin.models import LlmProvider
from domains.llm.models import (
    LLMRequest,
    LLMResponse,
    ProviderAuthError,
    ProviderHTTPError,
    ProviderTimeout,
)

#: Кэш OAuth-токена GigaChat в памяти процесса (ключ — id провайдера).
_GIGACHAT_TOKENS: dict[str, tuple[str, float]] = {}
_GIGACHAT_LOCK = asyncio.Lock()


class BaseAdapter:
    """Базовый адаптер: общий HTTP-вызов, ретраи, таймауты."""

    def __init__(
        self,
        provider: LlmProvider,
        api_key: str | None,
        client: httpx.AsyncClient,
        config: Settings,
    ) -> None:
        self.provider = provider
        self.api_key = api_key
        self.client = client
        self.config = config

    async def _send(
        self,
        method: str,
        url: str,
        *,
        headers: dict[str, str] | None = None,
        json: dict[str, Any] | None = None,
        data: dict[str, str] | None = None,
    ) -> httpx.Response:
        attempts = max(1, self.config.llm_retries + 1)
        for attempt in range(attempts):
            try:
                response = await self.client.request(
                    method,
                    url,
                    headers=headers,
                    json=json,
                    data=data,
                    timeout=self.config.llm_timeout_s,
                )
            except httpx.TimeoutException as exc:
                if attempt + 1 >= attempts:
                    raise ProviderTimeout(
                        f"LLM provider {self.provider.name}: timeout"
                    ) from exc
                continue
            except httpx.TransportError as exc:
                if attempt + 1 >= attempts:
                    raise ProviderTimeout(
                        f"LLM provider {self.provider.name}: transport error"
                    ) from exc
                continue

            if response.status_code in {401, 403}:
                raise ProviderAuthError(self.provider.name)
            if response.status_code >= 500 and attempt + 1 < attempts:
                continue
            if response.status_code >= 400:
                raise ProviderHTTPError(
                    self.provider.name, response.status_code
                )
            return response
        raise ProviderTimeout(f"LLM provider {self.provider.name}: timeout")

    def _json(self, response: httpx.Response) -> dict[str, Any]:
        try:
            payload = response.json()
        except ValueError as exc:
            raise ProviderHTTPError(self.provider.name, 502) from exc
        if not isinstance(payload, dict):
            raise ProviderHTTPError(self.provider.name, 502)
        return payload

    def _response(
        self,
        *,
        text: str,
        tokens_in: int,
        tokens_out: int,
        started: float,
    ) -> LLMResponse:
        return LLMResponse(
            text=text,
            provider=self.provider.name,
            model=self.provider.model,
            tokens_in=max(0, tokens_in),
            tokens_out=max(0, tokens_out),
            cost_rub=0.0,
            latency_ms=int((time.perf_counter() - started) * 1000),
        )

    async def complete(self, request: LLMRequest) -> LLMResponse:
        """Выполнить запрос (реализуется адаптером)."""
        raise NotImplementedError


class OpenAICompatAdapter(BaseAdapter):
    """OpenAI-совместимый API (OpenAI, LM Studio, Ollama /v1)."""

    async def complete(self, request: LLMRequest) -> LLMResponse:
        started = time.perf_counter()
        url = f"{self.provider.base_url.rstrip('/')}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        response = await self._send(
            "POST",
            url,
            headers=headers,
            json={
                "model": self.provider.model,
                "messages": [
                    {"role": item.role, "content": item.content}
                    for item in request.messages
                ],
                "max_tokens": request.max_tokens,
                "temperature": request.temperature,
            },
        )
        payload = self._json(response)
        try:
            text = str(payload["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderHTTPError(self.provider.name, 502) from exc
        usage = payload.get("usage") or {}
        return self._response(
            text=text,
            tokens_in=int(usage.get("prompt_tokens") or 0),
            tokens_out=int(usage.get("completion_tokens") or 0),
            started=started,
        )


class YandexGPTAdapter(BaseAdapter):
    """YandexGPT REST (`/foundationModels/v1/completion`)."""

    async def complete(self, request: LLMRequest) -> LLMResponse:
        extra = self.provider.extra or {}
        folder_id = extra.get("folder_id")
        if not isinstance(folder_id, str) or not folder_id:
            raise ProviderHTTPError(self.provider.name, 500)
        started = time.perf_counter()
        url = f"{self.provider.base_url.rstrip('/')}/foundationModels/v1/completion"
        auth_type = str(extra.get("auth_type") or "api_key")
        auth = (
            f"Bearer {self.api_key}"
            if auth_type == "iam" and self.api_key
            else f"Api-Key {self.api_key or ''}"
        )
        response = await self._send(
            "POST",
            url,
            headers={
                "Content-Type": "application/json",
                "Authorization": auth,
            },
            json={
                "modelUri": f"gpt://{folder_id}/{self.provider.model}",
                "completionOptions": {
                    "stream": False,
                    "temperature": request.temperature,
                    "maxTokens": request.max_tokens,
                },
                "messages": [
                    {"role": item.role, "text": item.content}
                    for item in request.messages
                ],
            },
        )
        payload = self._json(response)
        try:
            text = str(payload["result"]["alternatives"][0]["message"]["text"])
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderHTTPError(self.provider.name, 502) from exc
        usage = payload.get("usage") or {}
        return self._response(
            text=text,
            tokens_in=int(usage.get("inputTextTokens") or 0),
            tokens_out=int(usage.get("completionTokens") or 0),
            started=started,
        )


class GigaChatAdapter(BaseAdapter):
    """GigaChat: OAuth `/api/v2/oauth` + `/api/v2/chat/completions`."""

    async def _access_token(self) -> str:
        key = str(self.provider.id)
        async with _GIGACHAT_LOCK:
            cached = _GIGACHAT_TOKENS.get(key)
            now = time.time()
            if cached is not None and cached[1] > now + 5:
                return cached[0]
            credentials = self.api_key or ""
            if ":" in credentials:
                credentials = base64.b64encode(
                    credentials.encode("utf-8")
                ).decode("ascii")
            scope = str((self.provider.extra or {}).get("scope") or
                        "GIGACHAT_API_PERS")
            response = await self._send(
                "POST",
                f"{self.provider.base_url.rstrip('/')}/api/v2/oauth",
                headers={
                    "Authorization": f"Basic {credentials}",
                    "Content-Type": "application/x-www-form-urlencoded",
                    "Accept": "application/json",
                },
                data={"scope": scope},
            )
            payload = self._json(response)
            token = payload.get("access_token")
            if not isinstance(token, str) or not token:
                raise ProviderAuthError(self.provider.name)
            expires_at = payload.get("expires_at")
            if isinstance(expires_at, (int, float)):
                expiry = float(expires_at)
                if expiry > 10_000_000_000:
                    expiry /= 1000.0
            else:
                expiry = now + int(payload.get("expires_in") or 1800)
            _GIGACHAT_TOKENS[key] = (token, expiry)
            return token

    async def complete(self, request: LLMRequest) -> LLMResponse:
        started = time.perf_counter()
        url = f"{self.provider.base_url.rstrip('/')}/api/v2/chat/completions"
        token = await self._access_token()
        payload = {
            "model": self.provider.model,
            "messages": [
                {"role": item.role, "content": item.content}
                for item in request.messages
            ],
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
        }
        try:
            response = await self._send(
                "POST",
                url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {token}",
                },
                json=payload,
            )
        except ProviderAuthError:
            # Токен мог истечь/быть отозван — сбросить кэш и повторить один раз.
            _GIGACHAT_TOKENS.pop(str(self.provider.id), None)
            token = await self._access_token()
            response = await self._send(
                "POST",
                url,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {token}",
                },
                json=payload,
            )
        data = self._json(response)
        try:
            text = str(data["choices"][0]["message"]["content"])
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderHTTPError(self.provider.name, 502) from exc
        usage = data.get("usage") or {}
        return self._response(
            text=text,
            tokens_in=int(usage.get("prompt_tokens") or 0),
            tokens_out=int(usage.get("completion_tokens") or 0),
            started=started,
        )


def build_adapter(
    provider: LlmProvider,
    api_key: str | None,
    client: httpx.AsyncClient,
    config: Settings | None = None,
) -> BaseAdapter:
    """Собрать адаптер по kind провайдера."""
    active = config or settings
    if provider.kind in {"openai", "ollama", "lmstudio"}:
        return OpenAICompatAdapter(provider, api_key, client, active)
    if provider.kind == "yandexgpt":
        return YandexGPTAdapter(provider, api_key, client, active)
    if provider.kind == "gigachat":
        return GigaChatAdapter(provider, api_key, client, active)
    raise ProviderHTTPError(provider.name, 500)
