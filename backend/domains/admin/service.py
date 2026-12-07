"""Бизнес-логика админки: пользователи, классы, провайдеры, квоты, аудит."""

import uuid
from datetime import UTC, date, datetime
from decimal import ROUND_HALF_UP, Decimal
from typing import Any
from urllib.parse import urlparse

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.crypto import KeyCipher, KeyDecryptionError, mask_api_key
from app.errors import (
    invalid_provider_kind,
    invalid_provider_url,
    not_found,
    self_protection,
    unprocessable,
)
from domains.admin.models import PROVIDER_KINDS, LlmProvider, LlmUsage
from domains.admin.schemas import (
    AdminClassOut,
    AdminUserOut,
    ProviderOut,
    QuotaOut,
)
from domains.audit import service as audit_svc
from domains.auth import service as auth_svc
from domains.auth.models import User
from domains.classes.models import ClassMember, Classroom


def _now() -> datetime:
    return datetime.now(UTC)


def user_out(user: User, *, include_pii: bool = True) -> AdminUserOut:
    """DTO пользователя; auditor получает только служебные поля (без ПДн)."""
    return AdminUserOut(
        id=str(user.id),
        role=user.role,
        display_name=user.display_name if include_pii else "[name]",
        email=user.email if include_pii else None,
        login=user.login if include_pii else None,
        is_active=user.is_active,
        created_at=user.created_at,
    )


async def list_users(
    session: AsyncSession,
    *,
    role: str | None,
    q: str | None,
    limit: int,
    offset: int,
    include_pii: bool = True,
) -> tuple[list[AdminUserOut], int]:
    """Пользователи с фильтрами role/q и пагинацией."""
    conditions = []
    if role is not None:
        conditions.append(User.role == role)
    if q:
        pattern = f"%{q.strip()}%"
        if include_pii:
            conditions.append(
                or_(
                    User.display_name.ilike(pattern),
                    User.email.ilike(pattern),
                    User.login.ilike(pattern),
                )
            )
        else:
            # auditor: поиск только по служебному полю role, без ПДн.
            conditions.append(User.role.ilike(pattern))
    total = int(
        await session.scalar(
            select(func.count()).select_from(User).where(*conditions)
        )
        or 0
    )
    rows = (
        await session.execute(
            select(User)
            .where(*conditions)
            .order_by(User.created_at.desc(), User.id)
            .limit(limit)
            .offset(offset)
        )
    ).scalars()
    return [user_out(user, include_pii=include_pii) for user in rows], total


async def update_user(
    session: AsyncSession,
    admin: User,
    user_id: uuid.UUID,
    *,
    role: str | None,
    is_active: bool | None,
) -> User:
    """Изменить роль/активность; себя понизить/деактивировать нельзя."""
    user = await session.get(User, user_id)
    if user is None:
        raise not_found("Пользователь не найден", code="user_not_found")
    if user.id == admin.id and (
        (role is not None and role != admin.role) or is_active is False
    ):
        raise self_protection("Нельзя понизить или деактивировать себя")

    if role is not None and role != user.role:
        user = await auth_svc.change_user_role(session, user.id, role)
    if is_active is not None:
        user.is_active = is_active
    await session.flush()
    await audit_svc.record(
        session,
        admin,
        "admin.user.updated",
        target=audit_svc.user_target(user.id),
        meta={
            "role": user.role,
            "isActive": user.is_active,
        },
    )
    return user


async def list_classes(session: AsyncSession) -> list[AdminClassOut]:
    """Классы с числом учеников; без ПДн учеников."""
    rows = (
        await session.execute(
            select(Classroom, func.count(ClassMember.student_id))
            .outerjoin(ClassMember, ClassMember.class_id == Classroom.id)
            .group_by(Classroom.id)
            .order_by(Classroom.grade, Classroom.name)
        )
    ).all()
    return [
        AdminClassOut(
            id=str(classroom.id),
            name=classroom.name,
            grade=classroom.grade,
            owner_teacher_id=str(classroom.owner_teacher_id),
            member_count=int(count),
        )
        for classroom, count in rows
    ]


def _validate_provider(kind: str, base_url: str) -> None:
    """Проверить kind и http(s)-URL провайдера."""
    if kind not in PROVIDER_KINDS:
        raise invalid_provider_kind(f"Недопустимый kind: {kind!r}")
    parsed = urlparse(base_url.strip())
    if (
        parsed.scheme not in {"http", "https"}
        or not parsed.netloc
        or " " in base_url
    ):
        raise invalid_provider_url("baseUrl должен быть http(s)-URL")


def _provider_out(provider: LlmProvider, cipher: KeyCipher) -> ProviderOut:
    masked: str | None = None
    if provider.api_key_enc:
        try:
            masked = mask_api_key(cipher.decrypt(provider.api_key_enc))
        except KeyDecryptionError:
            masked = "sk-***"
    return ProviderOut(
        id=str(provider.id),
        kind=provider.kind,
        name=provider.name,
        base_url=provider.base_url,
        model=provider.model,
        api_key_masked=masked,
        enabled=provider.enabled,
        priority=provider.priority,
        monthly_budget_rub=(
            float(provider.monthly_budget_rub)
            if provider.monthly_budget_rub is not None
            else None
        ),
        monthly_token_limit=provider.monthly_token_limit,
        extra=provider.extra or {},
        created_at=provider.created_at,
        updated_at=provider.updated_at,
    )


async def list_providers(
    session: AsyncSession, cipher: KeyCipher
) -> list[ProviderOut]:
    """Все провайдеры в порядке приоритета."""
    rows = (
        await session.execute(
            select(LlmProvider).order_by(
                LlmProvider.priority, LlmProvider.name
            )
        )
    ).scalars()
    return [_provider_out(provider, cipher) for provider in rows]


async def get_provider(
    session: AsyncSession, provider_id: uuid.UUID
) -> LlmProvider:
    """Найти провайдера или 404 provider_not_found."""
    provider = await session.get(LlmProvider, provider_id)
    if provider is None:
        raise not_found("Провайдер не найден", code="provider_not_found")
    return provider


async def create_provider(
    session: AsyncSession,
    admin: User,
    cipher: KeyCipher,
    *,
    kind: str,
    name: str,
    base_url: str,
    model: str,
    api_key: str | None,
    enabled: bool,
    priority: int,
    monthly_budget_rub: float | None,
    monthly_token_limit: int | None,
    extra: dict[str, Any] | None = None,
) -> ProviderOut:
    """Создать провайдера; ключ шифруется, в аудит не попадает."""
    _validate_provider(kind, base_url)
    key = (api_key or "").strip()
    if api_key is not None and not key:
        raise unprocessable("apiKey не может быть пустым")
    provider = LlmProvider(
        kind=kind,
        name=name.strip(),
        base_url=base_url.strip(),
        model=model.strip(),
        api_key_enc=cipher.encrypt(key) if key else None,
        enabled=enabled,
        priority=priority,
        monthly_budget_rub=monthly_budget_rub,
        monthly_token_limit=monthly_token_limit,
        extra=extra or {},
    )
    session.add(provider)
    await session.flush()
    await session.refresh(provider)
    await audit_svc.record(
        session,
        admin,
        "admin.provider.created",
        target=f"provider:{provider.id}",
        meta={"kind": provider.kind, "hasKey": bool(key)},
    )
    if key:
        await audit_svc.record(
            session,
            admin,
            "admin.provider.key_rotated",
            target=f"provider:{provider.id}",
            meta={"kind": provider.kind},
        )
    return _provider_out(provider, cipher)


async def update_provider(
    session: AsyncSession,
    admin: User,
    cipher: KeyCipher,
    provider_id: uuid.UUID,
    *,
    fields: dict[str, Any],
) -> ProviderOut:
    """Обновить провайдера; apiKey (если передан) заменяет ключ."""
    provider = await get_provider(session, provider_id)
    if "kind" in fields and fields["kind"] is not None:
        _validate_provider(str(fields["kind"]), provider.base_url)
        provider.kind = str(fields["kind"])
    if "base_url" in fields and fields["base_url"] is not None:
        _validate_provider(provider.kind, str(fields["base_url"]))
        provider.base_url = str(fields["base_url"]).strip()
    if "name" in fields and fields["name"] is not None:
        provider.name = str(fields["name"]).strip()
    if "model" in fields and fields["model"] is not None:
        provider.model = str(fields["model"]).strip()
    if "enabled" in fields and fields["enabled"] is not None:
        provider.enabled = bool(fields["enabled"])
    if "priority" in fields and fields["priority"] is not None:
        provider.priority = int(fields["priority"])
    if "monthly_budget_rub" in fields:
        provider.monthly_budget_rub = fields["monthly_budget_rub"]
    if "monthly_token_limit" in fields:
        provider.monthly_token_limit = fields["monthly_token_limit"]
    if "extra" in fields and fields["extra"] is not None:
        provider.extra = fields["extra"]

    rotated = False
    if fields.get("api_key") is not None:
        key = str(fields["api_key"]).strip()
        if not key:
            raise unprocessable("apiKey не может быть пустым")
        provider.api_key_enc = cipher.encrypt(key)
        rotated = True

    await session.flush()
    await session.refresh(provider)
    await audit_svc.record(
        session,
        admin,
        "admin.provider.updated",
        target=f"provider:{provider.id}",
        meta={
            "kind": provider.kind,
            "enabled": provider.enabled,
            "keyRotated": rotated,
        },
    )
    if rotated:
        await audit_svc.record(
            session,
            admin,
            "admin.provider.key_rotated",
            target=f"provider:{provider.id}",
            meta={"kind": provider.kind},
        )
    return _provider_out(provider, cipher)


async def disable_provider(
    session: AsyncSession,
    admin: User,
    cipher: KeyCipher,
    provider_id: uuid.UUID,
) -> ProviderOut:
    """Soft-delete: enabled=false (ключ сохраняется для ротации)."""
    provider = await get_provider(session, provider_id)
    provider.enabled = False
    await session.flush()
    await session.refresh(provider)
    await audit_svc.record(
        session,
        admin,
        "admin.provider.updated",
        target=f"provider:{provider.id}",
        meta={"enabled": False, "softDeleted": True},
    )
    return _provider_out(provider, cipher)


def _month_start() -> date:
    return date.today().replace(day=1)


async def list_quotas(session: AsyncSession) -> tuple[list[QuotaOut], str]:
    """FinOps-сводка по провайдерам за текущий месяц."""
    providers = list(
        (await session.execute(select(LlmProvider))).scalars()
    )
    start = _month_start()
    rows = (
        await session.execute(
            select(
                LlmUsage.provider_id,
                func.coalesce(func.sum(LlmUsage.tokens_in), 0),
                func.coalesce(func.sum(LlmUsage.tokens_out), 0),
                func.coalesce(func.sum(LlmUsage.cost_rub), 0),
                func.coalesce(func.sum(LlmUsage.calls), 0),
            )
            .where(LlmUsage.day >= start)
            .group_by(LlmUsage.provider_id)
        )
    ).all()
    usage = {
        provider_id: (
            int(tokens_in),
            int(tokens_out),
            cost if isinstance(cost, Decimal) else Decimal(str(cost)),
            int(calls),
        )
        for provider_id, tokens_in, tokens_out, cost, calls in rows
    }
    items: list[QuotaOut] = []
    for provider in providers:
        tokens_in, tokens_out, cost, calls = usage.get(
            provider.id, (0, 0, Decimal("0"), 0)
        )
        budget = (
            float(provider.monthly_budget_rub)
            if provider.monthly_budget_rub is not None
            else settings.llm_monthly_budget_rub
        )
        token_limit = (
            provider.monthly_token_limit
            if provider.monthly_token_limit is not None
            else settings.llm_monthly_token_limit
        )
        total_tokens = tokens_in + tokens_out
        budget_dec = Decimal(str(budget))
        cost_display = float(
            cost.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        )
        remaining = max(Decimal("0"), budget_dec - cost)
        budget_warning = (
            budget_dec > 0 and cost > budget_dec * Decimal("0.8")
        )
        items.append(
            QuotaOut(
                provider_id=str(provider.id),
                provider_name=provider.name,
                tokens_in=tokens_in,
                tokens_out=tokens_out,
                tokens_total=total_tokens,
                cost_rub=cost_display,
                calls=calls,
                budget_limit_rub=budget,
                budget_remaining_rub=float(
                    remaining.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                ),
                token_limit=token_limit,
                tokens_remaining=max(0, token_limit - total_tokens),
                over_budget=cost > budget_dec or total_tokens > token_limit,
                budget_warning=budget_warning,
            )
        )
    return items, start.isoformat()


async def update_quota(
    session: AsyncSession,
    admin: User,
    provider_id: uuid.UUID,
    *,
    monthly_budget_rub: float | None,
    monthly_token_limit: int | None,
) -> None:
    """Переопределить лимиты провайдера (null = использовать env)."""
    provider = await get_provider(session, provider_id)
    provider.monthly_budget_rub = (
        Decimal(str(monthly_budget_rub))
        if monthly_budget_rub is not None
        else None
    )
    provider.monthly_token_limit = monthly_token_limit
    await session.flush()
    await audit_svc.record(
        session,
        admin,
        "admin.quota.updated",
        target=f"provider:{provider.id}",
        meta={
            "budgetRub": monthly_budget_rub,
            "tokenLimit": monthly_token_limit,
        },
    )


async def list_audit(
    session: AsyncSession,
    *,
    action: str | None,
    actor_id: uuid.UUID | None,
    limit: int,
    offset: int,
) -> tuple[list[dict[str, Any]], int]:
    """Append-only аудит с фильтрами; meta уже без ПДн."""
    from domains.audit.models import AuditLog

    conditions = []
    if action:
        conditions.append(AuditLog.action == action)
    if actor_id is not None:
        conditions.append(AuditLog.actor_id == actor_id)
    total = int(
        await session.scalar(
            select(func.count()).select_from(AuditLog).where(*conditions)
        )
        or 0
    )
    rows = (
        await session.execute(
            select(AuditLog)
            .where(*conditions)
            .order_by(AuditLog.at.desc(), AuditLog.id)
            .limit(limit)
            .offset(offset)
        )
    ).scalars()
    return [
        {
            "id": str(row.id),
            "actor_id": str(row.actor_id) if row.actor_id else None,
            "action": row.action,
            "target": row.target,
            "at": row.at,
            "meta": row.meta,
        }
        for row in rows
    ], total
