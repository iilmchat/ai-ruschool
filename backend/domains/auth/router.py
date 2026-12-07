"""Роутер /api/v1/auth и /api/v1/admin (SPEC § 2, ADR-005).

Refresh — HttpOnly-cookie с path ``/api/v1/auth``; access — Bearer 15 мин.
Rate-limit и lockout — Redis. После регистрации пользователь сразу получает
сессию (для ученика — вместе со вступлением в класс по инвайт-коду).
"""

import hashlib
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from redis.asyncio import Redis

from app.base import CamelModel
from app.config import settings
from app.deps import CurrentUser, DbSession, require_role
from app.errors import (
    forbidden,
    internal_error,
    refresh_invalid,
    too_many_requests,
    unprocessable,
)
from app.ratelimit import (
    clear_account_failures,
    enforce_rate_limit,
    is_locked_out,
    register_auth_failure,
)
from app.schemas import Envelope
from app.security import create_access_token
from db.session import db_context
from domains.audit import service as audit_svc
from domains.auth import service as auth_svc
from domains.auth.models import User
from domains.auth.schemas import (
    AuthOut,
    LoginIn,
    RegisterIn,
    RoleUpdateIn,
    TokenOut,
    UserOut,
    user_out,
)

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
admin_router = APIRouter(prefix="/api/v1/admin", tags=["admin"])

AdminOnly = Annotated[User, Depends(require_role("admin"))]


class MessageOut(CamelModel):
    """Простой ответ об успешном действии."""

    ok: bool = True


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _redis(request: Request) -> Redis:
    client: Redis | None = getattr(request.app.state, "redis", None)
    if client is None:
        raise internal_error("Redis недоступен")
    return client


def _account_hash(account: str) -> str:
    return hashlib.sha256(account.strip().lower().encode("utf-8")).hexdigest()


def _set_refresh_cookie(response: Response, raw_token: str) -> None:
    response.set_cookie(
        settings.refresh_cookie_name,
        raw_token,
        max_age=settings.jwt_refresh_ttl_days * 24 * 3600,
        httponly=True,
        secure=settings.env == "production",
        samesite="lax",
        path=settings.refresh_cookie_path,
    )


def _auth_out(user: User) -> AuthOut:
    return AuthOut(
        access_token=create_access_token(user.id, user.role),
        user=user_out(user),
    )


@router.post(
    "/register", status_code=status.HTTP_201_CREATED, response_model=Envelope[AuthOut]
)
async def register(
    payload: RegisterIn,
    request: Request,
    response: Response,
    session: DbSession,
) -> Envelope[AuthOut]:
    """Зарегистрировать staff/parent (email) или ученика (логин+инвайт-код)."""
    await enforce_rate_limit(
        _redis(request),
        f"register:{_client_ip(request)}",
        limit=settings.ratelimit_register_limit,
        window_s=settings.ratelimit_register_window_s,
    )
    if payload.role in {"admin", "auditor"} and settings.env == "production":
        raise forbidden(
            "Регистрация привилегированной роли в production отключена"
        )

    # Контекст admin нужен только на время создания ученика и class_members
    # (RLS WITH CHECK для вставки членства). Транзакция ещё не начата.
    async with db_context(None, "admin"):
        user, classroom = await auth_svc.register_user(
            session,
            role=payload.role,
            email=str(payload.email) if payload.email else None,
            login=payload.login,
            password=payload.password,
            display_name=payload.display_name,
            age_group=payload.age_group,
            invite_code=payload.invite_code,
        )
        raw = await auth_svc.create_refresh_session(
            session, user, request.headers.get("user-agent")
        )
        await audit_svc.record(
            session,
            user,
            "auth.register",
            target=audit_svc.user_target(user.id),
            meta={"role": user.role},
        )
        if classroom is not None:
            await audit_svc.record(
                session,
                user,
                "classes.join",
                target=f"class:{classroom.id}",
                meta={"source": "register"},
            )
        await session.commit()

    _set_refresh_cookie(response, raw)
    return Envelope(data=_auth_out(user))


@router.post("/login", response_model=Envelope[AuthOut])
async def login(
    payload: LoginIn,
    request: Request,
    response: Response,
    session: DbSession,
) -> Envelope[AuthOut]:
    """Вход staff/parent по email или ученика по инвайт-коду + логину."""
    redis = _redis(request)
    ip = _client_ip(request)
    account = str(payload.email) if payload.email else (payload.login or "")
    if not account:
        raise unprocessable("Укажите email или логин с инвайт-кодом")
    if await is_locked_out(redis, account=account, ip=ip):
        raise too_many_requests(
            "Слишком много неудачных попыток входа; повторите позже"
        )

    # Login — до аутентификации: ученик входит по коду класса, а RLS скрывает
    # class_members от anonymous. Credentials проверяются в контексте admin.
    async with db_context(None, "admin"):
        try:
            if payload.email is not None:
                user = await auth_svc.authenticate_email(
                    session, str(payload.email), payload.password
                )
            elif payload.login and payload.invite_code:
                user = await auth_svc.authenticate_student(
                    session, payload.invite_code, payload.login, payload.password
                )
            else:
                raise unprocessable("Ученику нужны логин и инвайт-код класса")
        except HTTPException as exc:
            await register_auth_failure(redis, account=account, ip=ip)
            await audit_svc.record(
                session,
                None,
                "auth.login.failed",
                meta={"accountHash": _account_hash(account)},
            )
            await session.commit()
            raise exc

        await clear_account_failures(redis, account)
        raw = await auth_svc.create_refresh_session(
            session, user, request.headers.get("user-agent")
        )
        await audit_svc.record(
            session,
            user,
            "auth.login.success",
            target=audit_svc.user_target(user.id),
            meta={"role": user.role},
        )
        await session.commit()

    _set_refresh_cookie(response, raw)
    return Envelope(data=_auth_out(user))


@router.post("/refresh", response_model=Envelope[TokenOut])
async def refresh(
    request: Request, response: Response, session: DbSession
) -> Envelope[TokenOut]:
    """Ротировать refresh-cookie и выдать новый access-токен."""
    raw = request.cookies.get(settings.refresh_cookie_name)
    if not raw:
        raise refresh_invalid("Refresh-cookie отсутствует")
    user, new_raw = await auth_svc.rotate_refresh_session(
        session, raw, request.headers.get("user-agent")
    )
    await audit_svc.record(
        session,
        user,
        "auth.refresh",
        target=audit_svc.user_target(user.id),
    )
    await session.commit()
    _set_refresh_cookie(response, new_raw)
    return Envelope(
        data=TokenOut(access_token=create_access_token(user.id, user.role))
    )


@router.post("/logout", response_model=Envelope[MessageOut])
async def logout(
    request: Request, response: Response, session: DbSession
) -> Envelope[MessageOut]:
    """Отозвать refresh-сессию и удалить cookie."""
    raw = request.cookies.get(settings.refresh_cookie_name)
    if raw:
        await auth_svc.revoke_refresh_session(session, raw)
        await session.commit()
    response.delete_cookie(
        settings.refresh_cookie_name, path=settings.refresh_cookie_path
    )
    return Envelope(data=MessageOut())


@router.get("/me", response_model=Envelope[UserOut])
async def me(user: CurrentUser) -> Envelope[UserOut]:
    """Профиль текущего пользователя (роль, возрастная группа, контакты)."""
    return Envelope(data=user_out(user))


@admin_router.patch(
    "/users/{user_id}/role", response_model=Envelope[UserOut]
)
async def change_role(
    user_id: str,
    payload: RoleUpdateIn,
    admin: AdminOnly,
    session: DbSession,
) -> Envelope[UserOut]:
    """Сменить роль пользователя (только admin); сессии отзываются."""
    user = await auth_svc.change_user_role(session, user_id, payload.role)
    await audit_svc.record(
        session,
        admin,
        "auth.role.change",
        target=audit_svc.user_target(user.id),
        meta={"role": user.role},
    )
    return Envelope(data=user_out(user))
