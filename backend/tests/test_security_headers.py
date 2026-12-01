"""Тесты security-заголовков API (S-11b, ARCHITECTURE § 6)."""

from httpx import AsyncClient

EXPECTED = {
    "x-content-type-options": "nosniff",
    "x-frame-options": "DENY",
    "referrer-policy": "strict-origin-when-cross-origin",
    "permissions-policy": (
        "accelerometer=(), camera=(), geolocation=(), microphone=(), "
        "payment=(), usb=()"
    ),
    "cross-origin-opener-policy": "same-origin",
}


def _assert_security_headers(headers: dict[str, str]) -> None:
    for name, value in EXPECTED.items():
        assert headers.get(name) == value, f"нет/неверный заголовок {name}"


async def test_headers_on_success(client: AsyncClient) -> None:
    """Успешный ответ API несёт полный набор security-заголовков."""
    response = await client.get("/healthz")
    assert response.status_code == 200
    _assert_security_headers(dict(response.headers))


async def test_headers_on_error(client: AsyncClient) -> None:
    """Ошибочные ответы (401/404) тоже получают заголовки."""
    unauthorized = await client.get("/api/v1/auth/me")
    assert unauthorized.status_code == 401
    _assert_security_headers(dict(unauthorized.headers))

    missing = await client.get("/api/v1/definitely-missing")
    assert missing.status_code == 404
    _assert_security_headers(dict(missing.headers))


async def test_hsts_not_set_by_api(client: AsyncClient) -> None:
    """HSTS выставляет только prod-edge (deploy/nginx), не API."""
    response = await client.get("/healthz")
    assert "strict-transport-security" not in response.headers
