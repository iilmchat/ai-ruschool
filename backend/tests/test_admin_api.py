"""Тесты админ-API S-19a: RBAC, провайдеры, ключи, квоты, аудит (ADR-014)."""

import uuid
from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from httpx import AsyncClient

from app.config import settings
from app.crypto import KeyCipher, mask_api_key
from db.session import SessionLocal, db_context
from domains.admin.models import LlmUsage
from tests.helpers import (
    auth,
    classroom_with_student,
    register_admin,
    register_teacher,
)

_PROVIDER = {
    "kind": "openai",
    "name": "OpenAI test",
    "baseUrl": "https://api.openai.com/v1",
    "model": "gpt-4o-mini",
    "apiKey": "sk-test-1234",
    "priority": 10,
}


async def _create_provider(
    client: AsyncClient, token: str, **overrides: Any
) -> Any:
    payload = {**_PROVIDER, **overrides}
    return await client.post(
        "/api/v1/admin/providers", json=payload, headers=auth(token)
    )


async def _add_usage(
    provider_id: str,
    *,
    tokens_in: int = 100,
    tokens_out: int = 50,
    cost: str = "10",
    calls: int = 2,
) -> None:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                LlmUsage(
                    provider_id=uuid.UUID(provider_id),
                    day=date.today(),
                    tokens_in=tokens_in,
                    tokens_out=tokens_out,
                    cost_rub=Decimal(cost),
                    calls=calls,
                )
            )
            await session.commit()


async def test_admin_access_control(client: AsyncClient) -> None:
    """anon 401, student/teacher 403, admin 200."""
    anon = await client.get("/api/v1/admin/users")
    assert anon.status_code == 401
    assert anon.json()["data"] == {"code": "unauthorized"}

    teacher = await register_teacher(client)
    student_teacher = await classroom_with_student(client)
    for token in (teacher["accessToken"], student_teacher["student"]["accessToken"]):
        response = await client.get(
            "/api/v1/admin/users", headers=auth(token)
        )
        assert response.status_code == 403
        assert response.json()["data"] == {"code": "forbidden"}

    admin = await register_admin(client)
    ok = await client.get(
        "/api/v1/admin/users", headers=auth(admin["accessToken"])
    )
    assert ok.status_code == 200
    assert ok.json()["data"]["total"] >= 2


async def test_admin_users_filters_and_update(client: AsyncClient) -> None:
    """Список с role/q, PATCH роли/активности и self-protection."""
    admin = await register_admin(client)
    admin_headers = auth(admin["accessToken"])
    teacher = await register_teacher(client)

    filtered = await client.get(
        f"/api/v1/admin/users?role=teacher&q={teacher['user']['email']}",
        headers=admin_headers,
    )
    assert filtered.status_code == 200
    data = filtered.json()["data"]
    assert data["total"] == 1
    item = data["items"][0]
    assert item["email"] == teacher["user"]["email"]
    assert "passwordHash" not in item

    changed = await client.patch(
        f"/api/v1/admin/users/{teacher['user']['id']}",
        json={"role": "parent"},
        headers=admin_headers,
    )
    assert changed.status_code == 200, changed.text
    assert changed.json()["data"]["role"] == "parent"

    deactivated = await client.patch(
        f"/api/v1/admin/users/{teacher['user']['id']}",
        json={"isActive": False},
        headers=admin_headers,
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["data"]["isActive"] is False

    self_deactivate = await client.patch(
        f"/api/v1/admin/users/{admin['user']['id']}",
        json={"isActive": False},
        headers=admin_headers,
    )
    assert self_deactivate.status_code == 403
    assert self_deactivate.json()["data"] == {"code": "self_protection"}

    self_demote = await client.patch(
        f"/api/v1/admin/users/{admin['user']['id']}",
        json={"role": "teacher"},
        headers=admin_headers,
    )
    assert self_demote.status_code == 403

    audit = await client.get(
        "/api/v1/admin/audit?action=admin.user.updated",
        headers=admin_headers,
    )
    assert audit.status_code == 200
    assert audit.json()["data"]["total"] >= 2


async def test_admin_classes_without_student_pii(client: AsyncClient) -> None:
    """Классы: агрегаты, без полей/ПДн учеников."""
    setup = await classroom_with_student(client)
    admin = await register_admin(client)
    response = await client.get(
        "/api/v1/admin/classes", headers=auth(admin["accessToken"])
    )
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert len(items) == 1
    item = items[0]
    assert item["id"] == setup["classroom"]["id"]
    assert item["memberCount"] == 1
    assert set(item) == {
        "id",
        "name",
        "grade",
        "ownerTeacherId",
        "memberCount",
    }
    assert "student" not in response.text.lower()


async def test_provider_key_masking_and_rotation(client: AsyncClient) -> None:
    """Ключ write-only: маска, PUT без ключа не трогает, PUT с ключом — ротация."""
    admin = await register_admin(client)
    headers = auth(admin["accessToken"])

    created = await _create_provider(client, admin["accessToken"])
    assert created.status_code == 200, created.text
    provider = created.json()["data"]
    provider_id = provider["id"]
    assert provider["apiKeyMasked"] == "sk-***1234"
    assert "apiKey" not in provider
    assert "sk-test-1234" not in created.text

    renamed = await client.put(
        f"/api/v1/admin/providers/{provider_id}",
        json={"name": "OpenAI renamed"},
        headers=headers,
    )
    assert renamed.status_code == 200
    assert renamed.json()["data"]["apiKeyMasked"] == "sk-***1234"

    rotated = await client.put(
        f"/api/v1/admin/providers/{provider_id}",
        json={"apiKey": "sk-new-5678"},
        headers=headers,
    )
    assert rotated.status_code == 200
    assert rotated.json()["data"]["apiKeyMasked"] == "sk-***5678"

    listed = await client.get("/api/v1/admin/providers", headers=headers)
    assert listed.status_code == 200
    assert listed.json()["data"]["items"][0]["apiKeyMasked"] == "sk-***5678"
    assert "sk-new-5678" not in listed.text

    audit = await client.get(
        "/api/v1/admin/audit?action=admin.provider.key_rotated",
        headers=headers,
    )
    assert audit.status_code == 200
    assert audit.json()["data"]["total"] >= 2
    assert "sk-new-5678" not in audit.text
    assert "sk-test-1234" not in audit.text


async def test_provider_validation_and_soft_delete(client: AsyncClient) -> None:
    """Невалидные kind/baseUrl → 422; DELETE — soft (enabled=false)."""
    admin = await register_admin(client)
    headers = auth(admin["accessToken"])

    bad_kind = await _create_provider(
        client, admin["accessToken"], kind="unknown"
    )
    assert bad_kind.status_code == 422
    assert bad_kind.json()["data"] == {"code": "invalid_provider_kind"}

    bad_url = await _create_provider(
        client, admin["accessToken"], baseUrl="ftp://example.com"
    )
    assert bad_url.status_code == 422
    assert bad_url.json()["data"] == {"code": "invalid_provider_url"}

    created = await _create_provider(client, admin["accessToken"])
    provider_id = created.json()["data"]["id"]
    deleted = await client.delete(
        f"/api/v1/admin/providers/{provider_id}", headers=headers
    )
    assert deleted.status_code == 200
    assert deleted.json()["data"]["enabled"] is False


async def test_quotas_and_audit_filters(client: AsyncClient) -> None:
    """Квоты за месяц, переопределение лимитов и фильтры аудита."""
    admin = await register_admin(client)
    headers = auth(admin["accessToken"])
    created = await _create_provider(
        client,
        admin["accessToken"],
        monthlyBudgetRub=1000,
        monthlyTokenLimit=5000,
    )
    provider_id = created.json()["data"]["id"]
    await _add_usage(provider_id)

    quotas = await client.get("/api/v1/admin/quotas", headers=headers)
    assert quotas.status_code == 200
    item = quotas.json()["data"]["items"][0]
    assert item["tokensIn"] == 100
    assert item["tokensOut"] == 50
    assert item["tokensTotal"] == 150
    assert item["costRub"] == 10.0
    assert item["calls"] == 2
    assert item["budgetLimitRub"] == 1000.0
    assert item["budgetRemainingRub"] == 990.0
    assert item["tokenLimit"] == 5000
    assert item["tokensRemaining"] == 4850

    updated = await client.put(
        f"/api/v1/admin/quotas/{provider_id}",
        json={"monthlyBudgetRub": 5, "monthlyTokenLimit": 100},
        headers=headers,
    )
    assert updated.status_code == 200, updated.text
    after = updated.json()["data"]["items"][0]
    assert after["budgetLimitRub"] == 5.0
    assert after["tokenLimit"] == 100
    assert after["overBudget"] is True

    quota_audit = await client.get(
        "/api/v1/admin/audit?action=admin.quota.updated", headers=headers
    )
    assert quota_audit.json()["data"]["total"] == 1

    by_actor = await client.get(
        f"/api/v1/admin/audit?actorId={admin['user']['id']}",
        headers=headers,
    )
    assert by_actor.status_code == 200
    assert by_actor.json()["data"]["total"] >= 1
    assert "sk-test" not in by_actor.text


async def test_quota_budget_warning_and_cost_precision(
    client: AsyncClient,
) -> None:
    """costRub — 2 знака; >80 % бюджета → budgetWarning без блокировки."""
    admin = await register_admin(client)
    headers = auth(admin["accessToken"])
    created = await _create_provider(
        client,
        admin["accessToken"],
        monthlyBudgetRub=100,
        monthlyTokenLimit=100000,
    )
    provider_id = created.json()["data"]["id"]
    await _add_usage(
        provider_id,
        tokens_in=100,
        tokens_out=50,
        cost="80.555",
        calls=1,
    )

    quotas = await client.get("/api/v1/admin/quotas", headers=headers)
    assert quotas.status_code == 200
    item = quotas.json()["data"]["items"][0]
    assert item["costRub"] == 80.56
    assert item["budgetRemainingRub"] == 19.45
    assert item["budgetWarning"] is True
    assert item["overBudget"] is False

    updated = await client.put(
        f"/api/v1/admin/quotas/{provider_id}",
        json={"monthlyBudgetRub": 200},
        headers=headers,
    )
    assert updated.status_code == 200, updated.text
    relaxed = updated.json()["data"]["items"][0]
    assert relaxed["budgetWarning"] is False
    assert relaxed["costRub"] == 80.56


async def test_admin_rate_limit(
    client: AsyncClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Rate-limit /admin/*: превышение → 429 rate_limited."""
    monkeypatch.setattr(settings, "ratelimit_admin_limit", 1)
    admin = await register_admin(client)
    headers = auth(admin["accessToken"])
    first = await client.get("/api/v1/admin/users", headers=headers)
    assert first.status_code == 200
    second = await client.get("/api/v1/admin/users", headers=headers)
    assert second.status_code == 429
    assert second.json()["data"] == {"code": "rate_limited"}


def test_fernet_key_required_in_production_and_masking() -> None:
    """Prod без LLM_KEK не стартует; маска не раскрывает ключ."""
    with pytest.raises(RuntimeError, match="LLM_KEK"):
        KeyCipher(None, env="production")
    cipher = KeyCipher(None, env="development")
    token = cipher.encrypt("sk-secret-9999")
    assert "sk-secret-9999" not in token
    assert cipher.decrypt(token) == "sk-secret-9999"
    assert mask_api_key("sk-secret-9999") == "sk-***9999"
    assert mask_api_key(None) is None
