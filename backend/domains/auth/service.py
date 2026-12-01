"""Бизнес-логика auth (ADR-005).

Refresh — opaque-токен, в БД только SHA-256; при использовании ротируется.
Повторное использование отозванного токена отзывает все сессии пользователя
(защита от кражи cookie).
"""

import hashlib
import secrets
import uuid
from datetime import UTC, datetime, timedelta

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import (
    class_not_found,
    conflict,
    email_taken,
    invalid_credentials,
    not_found,
    refresh_invalid,
    unprocessable,
)
from app.security import hash_password, verify_password
from domains.auth.models import RefreshSession, User
from domains.classes.models import ClassMember, Classroom


def _now() -> datetime:
    return datetime.now(UTC)


def _hash_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _normalize_code(code: str) -> str:
    return code.strip().upper()


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    """Найти пользователя по нормализованному email."""
    stmt = select(User).where(User.email == email.strip().lower())
    return (await session.execute(stmt)).scalar_one_or_none()


async def get_user_by_login(session: AsyncSession, login: str) -> User | None:
    """Найти ученика по нормализованному логину."""
    stmt = select(User).where(User.login == login.strip().lower())
    return (await session.execute(stmt)).scalar_one_or_none()


async def find_class_by_invite(
    session: AsyncSession, invite_code: str
) -> Classroom | None:
    """Найти класс по инвайт-коду (без привязки к роли)."""
    stmt = select(Classroom).where(
        Classroom.invite_code == _normalize_code(invite_code)
    )
    return (await session.execute(stmt)).scalar_one_or_none()


async def register_user(
    session: AsyncSession,
    *,
    role: str,
    email: str | None,
    login: str | None,
    password: str,
    display_name: str,
    age_group: str | None,
    invite_code: str | None,
) -> tuple[User, Classroom | None]:
    """Создать пользователя; ученик сразу вступает в класс по инвайт-коду."""
    clean_name = display_name.strip()
    if not clean_name:
        raise unprocessable("Отображаемое имя не может быть пустым")

    classroom: Classroom | None = None
    if role == "student":
        if not login or not invite_code:
            raise unprocessable("Ученику нужны логин и инвайт-код класса")
        if email:
            raise unprocessable("Ученик регистрируется без email (минимум ПДн)")
        normalized_login = login.strip().lower()
        if await get_user_by_login(session, normalized_login) is not None:
            raise conflict("Логин уже занят")
        classroom = await find_class_by_invite(session, invite_code)
        if classroom is None:
            raise class_not_found("Код класса не найден")
        user = User(
            role="student",
            display_name=clean_name,
            email=None,
            login=normalized_login,
            password_hash=hash_password(password),
            age_group=age_group or "teen",
        )
    else:
        if not email:
            raise unprocessable("Для этой роли нужен email")
        if login or invite_code:
            raise unprocessable("Логин и инвайт-код предназначены только ученику")
        if await get_user_by_email(session, email) is not None:
            raise email_taken("Email уже зарегистрирован")
        user = User(
            role=role,
            display_name=clean_name,
            email=email.strip().lower(),
            login=None,
            password_hash=hash_password(password),
            age_group=age_group or "adult",
        )

    session.add(user)
    try:
        await session.flush()
        if classroom is not None:
            session.add(ClassMember(class_id=classroom.id, student_id=user.id))
            await session.flush()
    except IntegrityError as exc:
        await session.rollback()
        raise conflict("Пользователь с такими данными уже существует") from exc
    return user, classroom


async def authenticate_email(
    session: AsyncSession, email: str, password: str
) -> User:
    """Проверить email+пароль staff/parent; ошибки не раскрывают причину."""
    user = await get_user_by_email(session, email)
    if user is None or not verify_password(password, user.password_hash):
        raise invalid_credentials("Неверный email или пароль")
    if not user.is_active:
        raise invalid_credentials("Неверный email или пароль")
    return user


async def authenticate_student(
    session: AsyncSession, invite_code: str, login: str, password: str
) -> User:
    """Вход ученика по инвайт-коду класса + логину (без email)."""
    classroom = await find_class_by_invite(session, invite_code)
    user = await get_user_by_login(session, login)
    if classroom is None or user is None or user.role != "student":
        raise invalid_credentials("Неверный код класса или логин")
    if not verify_password(password, user.password_hash) or not user.is_active:
        raise invalid_credentials("Неверный код класса или логин")
    member = await session.get(ClassMember, (classroom.id, user.id))
    if member is None:
        raise invalid_credentials("Неверный код класса или логин")
    return user


async def create_refresh_session(
    session: AsyncSession, user: User, user_agent: str | None
) -> str:
    """Создать refresh-сессию и вернуть сырой opaque-токен (в БД — хэш)."""
    raw = secrets.token_urlsafe(48)
    session.add(
        RefreshSession(
            user_id=user.id,
            token_hash=_hash_token(raw),
            user_agent=(user_agent or "")[:512] or None,
            expires_at=_now() + timedelta(days=settings.jwt_refresh_ttl_days),
        )
    )
    await session.flush()
    return raw


async def rotate_refresh_session(
    session: AsyncSession, raw_token: str, user_agent: str | None
) -> tuple[User, str]:
    """Ротация refresh; повторное использование отозванного — отзыв всех сессий."""
    stmt = select(RefreshSession).where(
        RefreshSession.token_hash == _hash_token(raw_token)
    )
    row = (await session.execute(stmt)).scalar_one_or_none()
    now = _now()
    if row is None or row.expires_at < now:
        raise refresh_invalid("Refresh-токен недействителен")
    if row.revoked_at is not None:
        await session.execute(
            update(RefreshSession)
            .where(
                RefreshSession.user_id == row.user_id,
                RefreshSession.revoked_at.is_(None),
            )
            .values(revoked_at=now)
        )
        # Commit до raise: get_session иначе откатит отзыв вместе с 401.
        await session.commit()
        raise refresh_invalid("Refresh-токен отозван")
    user = await session.get(User, row.user_id)
    if user is None or not user.is_active:
        raise refresh_invalid("Пользователь недоступен")
    row.revoked_at = now
    new_raw = await create_refresh_session(session, user, user_agent)
    return user, new_raw


async def revoke_refresh_session(session: AsyncSession, raw_token: str) -> None:
    """Отозвать одну refresh-сессию по сырому токену."""
    await session.execute(
        update(RefreshSession)
        .where(
            RefreshSession.token_hash == _hash_token(raw_token),
            RefreshSession.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
    )


async def revoke_all_refresh_sessions(
    session: AsyncSession, user_id: uuid.UUID
) -> None:
    """Отозвать все активные refresh-сессии пользователя."""
    await session.execute(
        update(RefreshSession)
        .where(
            RefreshSession.user_id == user_id,
            RefreshSession.revoked_at.is_(None),
        )
        .values(revoked_at=_now())
    )


async def change_user_role(
    session: AsyncSession, user_id: uuid.UUID | str, role: str
) -> User:
    """Сменить роль и отозвать сессии (требуется повторный вход).

    Конверсия ученик↔staff запрещена: у ученика нет email, у staff нет логина
    (CHECK ``ck_users_identity``). Такие сценарии — отдельный flow S-05+.
    """
    try:
        normalized_id = uuid.UUID(str(user_id))
    except ValueError as exc:
        raise not_found("Пользователь не найден") from exc
    user = await session.get(User, normalized_id)
    if user is None:
        raise not_found("Пользователь не найден")
    if (user.role == "student") != (role == "student"):
        raise unprocessable("Конверсия ученик↔staff в этом спринте не поддерживается")
    user.role = role
    await revoke_all_refresh_sessions(session, user.id)
    await session.flush()
    return user
