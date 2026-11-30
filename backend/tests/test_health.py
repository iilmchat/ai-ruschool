"""Тесты служебных эндпоинтов /healthz и /api/v1/readyz (SPEC § 1)."""

from httpx import AsyncClient


async def test_healthz_ok(client: AsyncClient) -> None:
    """healthz: PostgreSQL и Redis доступны в dev-контуре."""
    resp = await client.get("/healthz")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["db"] is True
    assert body["redis"] is True


async def test_readyz_envelope(client: AsyncClient) -> None:
    """readyz: конверт {success, data, message}, миграции применены до head."""
    resp = await client.get("/api/v1/readyz")
    assert resp.status_code == 200
    body = resp.json()
    assert set(body) == {"success", "data", "message"}
    assert body["success"] is True
    assert body["message"] is None
    assert body["data"]["status"] == "ok"
    assert body["data"]["migrationsUpToDate"] is True
