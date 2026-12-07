"""Админ-API (S-19a, ADR-014): пользователи, классы, провайдеры, квоты, аудит.

Доступ — только `admin`; остальные роли получают 403 `forbidden`. Все маршруты
проходят rate-limit (429 `rate_limited`). Секреты провайдеров write-only.
"""

import uuid
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query, Request

from app.config import settings
from app.crypto import KeyCipher, get_cipher
from app.deps import DbSession, require_auditor_or_admin, require_role
from app.errors import internal_error, unprocessable
from app.ratelimit import enforce_rate_limit
from app.schemas import Envelope
from domains.admin import service as admin_svc
from domains.admin.schemas import (
    AdminClassListOut,
    AdminUserListOut,
    AdminUserOut,
    AdminUserUpdateIn,
    AuditListOut,
    AuditOut,
    ProviderCreateIn,
    ProviderListOut,
    ProviderOut,
    ProviderUpdateIn,
    QuotaListOut,
    QuotaUpdateIn,
)
from domains.auth.models import User

router = APIRouter(prefix="/api/v1/admin", tags=["admin"])

UserRole = Literal["student", "teacher", "parent", "admin", "auditor"]
CipherDep = Annotated[KeyCipher, Depends(get_cipher)]


async def _enforce_admin_rate_limit(request: Request, user: User) -> None:
    """Общий rate-limit для admin/auditor на /admin/*."""
    redis = getattr(request.app.state, "redis", None)
    if redis is None:
        raise internal_error("Redis недоступен")
    await enforce_rate_limit(
        redis,
        f"admin:{user.id}",
        settings.ratelimit_admin_limit,
        settings.ratelimit_admin_window_s,
    )


async def admin_guard(
    request: Request,
    admin: Annotated[User, Depends(require_role("admin"))],
) -> User:
    """Проверить admin и применить rate-limit на /admin/*."""
    await _enforce_admin_rate_limit(request, admin)
    return admin


async def auditor_guard(
    request: Request,
    user: Annotated[User, Depends(require_auditor_or_admin)],
) -> User:
    """Проверить auditor/admin (только GET) и применить rate-limit."""
    await _enforce_admin_rate_limit(request, user)
    return user


Admin = Annotated[User, Depends(admin_guard)]
Auditor = Annotated[User, Depends(auditor_guard)]


@router.get("/users", response_model=Envelope[AdminUserListOut])
async def list_users(
    actor: Auditor,
    session: DbSession,
    role: UserRole | None = Query(default=None),
    q: str | None = Query(default=None, max_length=100),
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Envelope[AdminUserListOut]:
    """Пользователи с фильтрами role/q; auditor видит только служебные поля."""
    items, total = await admin_svc.list_users(
        session,
        role=role,
        q=q,
        limit=limit,
        offset=offset,
        include_pii=actor.role == "admin",
    )
    return Envelope(
        data=AdminUserListOut(
            items=items, total=total, limit=limit, offset=offset
        )
    )


@router.patch("/users/{user_id}", response_model=Envelope[AdminUserOut])
async def update_user(
    user_id: uuid.UUID,
    payload: AdminUserUpdateIn,
    admin: Admin,
    session: DbSession,
) -> Envelope[AdminUserOut]:
    """Изменить роль/активность пользователя; себя — нельзя."""
    user = await admin_svc.update_user(
        session,
        admin,
        user_id,
        role=payload.role,
        is_active=payload.is_active,
    )
    return Envelope(data=admin_svc.user_out(user))


@router.get("/classes", response_model=Envelope[AdminClassListOut])
async def list_classes(
    actor: Auditor, session: DbSession
) -> Envelope[AdminClassListOut]:
    """Классы с числом учеников, без ПДн."""
    items = await admin_svc.list_classes(session)
    return Envelope(data=AdminClassListOut(items=items, total=len(items)))


@router.get("/providers", response_model=Envelope[ProviderListOut])
async def list_providers(
    actor: Auditor, session: DbSession, cipher: CipherDep
) -> Envelope[ProviderListOut]:
    """Список провайдеров; ключи — только маска."""
    items = await admin_svc.list_providers(session, cipher)
    return Envelope(data=ProviderListOut(items=items, total=len(items)))


@router.post("/providers", response_model=Envelope[ProviderOut])
async def create_provider(
    payload: ProviderCreateIn,
    admin: Admin,
    session: DbSession,
    cipher: CipherDep,
) -> Envelope[ProviderOut]:
    """Создать провайдера; apiKey шифруется и не возвращается."""
    provider = await admin_svc.create_provider(
        session,
        admin,
        cipher,
        kind=payload.kind,
        name=payload.name,
        base_url=payload.base_url,
        model=payload.model,
        api_key=payload.api_key,
        enabled=payload.enabled,
        priority=payload.priority,
        monthly_budget_rub=payload.monthly_budget_rub,
        monthly_token_limit=payload.monthly_token_limit,
        extra=payload.extra,
    )
    return Envelope(data=provider)


@router.put("/providers/{provider_id}", response_model=Envelope[ProviderOut])
async def update_provider(
    provider_id: uuid.UUID,
    payload: ProviderUpdateIn,
    admin: Admin,
    session: DbSession,
    cipher: CipherDep,
) -> Envelope[ProviderOut]:
    """Обновить провайдера; apiKey (если передан) заменяет ключ."""
    fields = payload.model_dump(exclude_unset=True)
    provider = await admin_svc.update_provider(
        session, admin, cipher, provider_id, fields=fields
    )
    return Envelope(data=provider)


@router.delete("/providers/{provider_id}", response_model=Envelope[ProviderOut])
async def delete_provider(
    provider_id: uuid.UUID,
    admin: Admin,
    session: DbSession,
    cipher: CipherDep,
) -> Envelope[ProviderOut]:
    """Soft-delete провайдера: enabled=false."""
    provider = await admin_svc.disable_provider(
        session, admin, cipher, provider_id
    )
    return Envelope(data=provider)


@router.get("/quotas", response_model=Envelope[QuotaListOut])
async def list_quotas(
    actor: Auditor, session: DbSession
) -> Envelope[QuotaListOut]:
    """FinOps-сводка за текущий месяц по провайдерам."""
    items, period_start = await admin_svc.list_quotas(session)
    return Envelope(
        data=QuotaListOut(
            items=items, total=len(items), period_start=period_start
        )
    )


@router.put("/quotas/{provider_id}", response_model=Envelope[QuotaListOut])
async def update_quota(
    provider_id: uuid.UUID,
    payload: QuotaUpdateIn,
    admin: Admin,
    session: DbSession,
) -> Envelope[QuotaListOut]:
    """Переопределить месячные лимиты провайдера (null — из env)."""
    if not payload.model_fields_set:
        raise unprocessable("Укажите monthlyBudgetRub или monthlyTokenLimit")
    provider = await admin_svc.get_provider(session, provider_id)
    budget = (
        payload.monthly_budget_rub
        if "monthly_budget_rub" in payload.model_fields_set
        else (
            float(provider.monthly_budget_rub)
            if provider.monthly_budget_rub is not None
            else None
        )
    )
    tokens = (
        payload.monthly_token_limit
        if "monthly_token_limit" in payload.model_fields_set
        else provider.monthly_token_limit
    )
    await admin_svc.update_quota(
        session,
        admin,
        provider_id,
        monthly_budget_rub=budget,
        monthly_token_limit=tokens,
    )
    items, period_start = await admin_svc.list_quotas(session)
    return Envelope(
        data=QuotaListOut(
            items=items, total=len(items), period_start=period_start
        )
    )


@router.get("/audit", response_model=Envelope[AuditListOut])
async def list_audit(
    actor: Auditor,
    session: DbSession,
    action: str | None = Query(default=None, max_length=120),
    actor_id: uuid.UUID | None = Query(default=None, alias="actorId"),
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Envelope[AuditListOut]:
    """Append-only аудит с фильтрами action/actorId."""
    items, total = await admin_svc.list_audit(
        session,
        action=action,
        actor_id=actor_id,
        limit=limit,
        offset=offset,
    )
    return Envelope(
        data=AuditListOut(
            items=[AuditOut(**item) for item in items],
            total=total,
            limit=limit,
            offset=offset,
        )
    )
