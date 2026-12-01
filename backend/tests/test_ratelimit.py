"""Тесты rate-limit/lockout: конфигурируемость и 429 ``rate_limited`` (S-11b)."""

import pytest
from httpx import AsyncClient

from app.config import settings
from tests.helpers import PASSWORD, unique


def _payload(email: str) -> dict[str, str]:
    return {
        "role": "teacher",
        "email": email,
        "password": PASSWORD,
        "displayName": "Учитель",
    }


async def test_rate_limit_defaults_match_s04() -> None:
    """Дефолты настроек совпадают с прежними константами S-04."""
    assert settings.ratelimit_auth_fail_threshold == 5
    assert settings.ratelimit_auth_fail_window_s == 60
    assert settings.ratelimit_auth_lockout_s == 600
    assert settings.ratelimit_auth_ip_fail_threshold == 50
    assert settings.ratelimit_auth_ip_lockout_s == 60
    assert settings.ratelimit_register_limit == 10
    assert settings.ratelimit_submission_limit == 10


async def test_register_limit_from_settings(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Лимит регистрации читается из настроек; превышение — 429 rate_limited."""
    monkeypatch.setattr(settings, "ratelimit_register_limit", 1)
    monkeypatch.setattr(settings, "ratelimit_register_window_s", 60)

    first = await client.post(
        "/api/v1/auth/register", json=_payload(f"{unique('rl')}@example.com")
    )
    assert first.status_code == 201, first.text

    second = await client.post(
        "/api/v1/auth/register", json=_payload(f"{unique('rl')}@example.com")
    )
    assert second.status_code == 429, second.text
    assert second.json()["success"] is False
    assert second.json()["data"] == {"code": "rate_limited"}


async def test_account_lockout_configurable(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Порог per-account lockout настраивается; блокировка — 429 rate_limited."""
    monkeypatch.setattr(settings, "ratelimit_auth_fail_threshold", 2)
    monkeypatch.setattr(settings, "ratelimit_auth_lockout_s", 30)

    creds = {"email": f"{unique('lock')}@example.com", "password": "wrong-password"}
    first = await client.post("/api/v1/auth/login", json=creds)
    assert first.status_code == 401
    second = await client.post("/api/v1/auth/login", json=creds)
    assert second.status_code == 401

    locked = await client.post("/api/v1/auth/login", json=creds)
    assert locked.status_code == 429, locked.text
    assert locked.json()["data"] == {"code": "rate_limited"}
