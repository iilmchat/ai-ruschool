"""Smoke-тесты каркаса: Swagger UI и OpenAPI-схема доступны."""

from httpx import AsyncClient


async def test_docs_available(client: AsyncClient) -> None:
    """Swagger UI отдаётся по /docs."""
    resp = await client.get("/docs")
    assert resp.status_code == 200
    assert "swagger" in resp.text.lower()


async def test_openapi_schema(client: AsyncClient) -> None:
    """OpenAPI-схема содержит служебные эндпоинты каркаса."""
    resp = await client.get("/openapi.json")
    assert resp.status_code == 200
    paths = resp.json()["paths"]
    assert "/healthz" in paths
    assert "/api/v1/readyz" in paths
