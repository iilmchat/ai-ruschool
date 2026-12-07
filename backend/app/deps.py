"""FastAPI-зависимости auth: текущий пользователь и RBAC-роли."""

import uuid
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import forbidden, unauthorized
from app.security import decode_token
from db.session import get_session
from domains.auth.models import User

_bearer = HTTPBearer(auto_error=False)

DbSession = Annotated[AsyncSession, Depends(get_session)]


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    session: AsyncSession = Depends(get_session),
) -> User:
    """Разобрать Bearer access-JWT и вернуть активного пользователя."""
    if credentials is None:
        raise unauthorized()
    payload = decode_token(credentials.credentials)
    if payload is None:
        raise unauthorized("Access-токен недействителен")
    try:
        user_id = uuid.UUID(str(payload.get("sub")))
    except (ValueError, TypeError):
        raise unauthorized("Access-токен недействителен") from None
    user = await session.get(User, user_id)
    if user is None or not user.is_active:
        raise unauthorized("Пользователь недоступен")
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def require_role(*allowed: str) -> Callable[..., Awaitable[User]]:
    """Фабрика зависимостей: одна из ролей; admin проходит всегда."""

    async def checker(user: CurrentUser) -> User:
        if user.role not in allowed and user.role != "admin":
            raise forbidden("Недостаточно прав")
        return user

    return checker


async def require_auditor_or_admin(user: CurrentUser) -> User:
    """Read-only админ-доступ: auditor или admin (мутации — только admin)."""
    if user.role not in {"auditor", "admin"}:
        raise forbidden("Недостаточно прав")
    return user
