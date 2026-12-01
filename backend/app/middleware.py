"""HTTP-middleware: выставить RLS-контекст из access-JWT на время запроса.

Контекст нужен до первого SQL-запроса, поэтому он ставится в middleware, а не
в зависимости ``get_current_user``. Невалидный/отсутствующий токен даёт
fail-closed ``anonymous``; сам отказ 401 формирует auth-зависимость.
"""

from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.security import decode_token
from db.session import ALLOWED_DB_ROLES, db_context


class RLSContextMiddleware(BaseHTTPMiddleware):
    """Установить ``app.current_user_id``/``role`` для транзакций запроса."""

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        """Определить принципала по Bearer-токену и выполнить запрос в контексте."""
        user_id: str | None = None
        role = "anonymous"
        authorization = request.headers.get("authorization", "")
        if authorization.lower().startswith("bearer "):
            payload = decode_token(authorization.split(" ", 1)[1].strip())
            if payload is not None:
                candidate = payload.get("role")
                sub = payload.get("sub")
                if isinstance(candidate, str) and candidate in ALLOWED_DB_ROLES:
                    role = candidate
                    user_id = str(sub) if sub is not None else None
        async with db_context(user_id, role):
            return await call_next(request)
