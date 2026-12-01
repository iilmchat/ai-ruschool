"""Security-заголовки API (ARCHITECTURE § 6, S-11b).

Middleware добавляет к каждому ответу (включая ошибки 401/403/422/429/500)
базовый набор защитных заголовков. HSTS здесь **не** выставляется: TLS
терминируется на edge (``deploy/nginx``), где и живёт ``Strict-Transport-Security``
— иначе dev/staging по HTTP получили бы «залипание» HTTPS в браузере.
"""

from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

#: Минимальный Permissions-Policy: отключаем датчики и платежи, которые
#: платформе не нужны (принцип наименьших привилегий).
PERMISSIONS_POLICY = (
    "accelerometer=(), camera=(), geolocation=(), microphone=(), "
    "payment=(), usb=()"
)

#: Заголовки, общие для API-ответов. CSP на API не нужен (нет HTML),
#: CSP фронтенда — в nginx (``frontend/nginx.conf``, ``deploy/nginx``).
SECURITY_HEADERS: dict[str, str] = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": PERMISSIONS_POLICY,
    "Cross-Origin-Opener-Policy": "same-origin",
}


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Добавить security-заголовки, не перезаписывая уже выставленные."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Пропустить запрос и дополнить ответ защитными заголовками."""
        response = await call_next(request)
        for name, value in SECURITY_HEADERS.items():
            response.headers.setdefault(name, value)
        return response
