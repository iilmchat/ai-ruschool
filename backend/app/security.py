"""Безопасность: Argon2id-пароли и access-JWT (ADR-005).

Refresh-токены — opaque, хранятся только SHA-256-хэшем в БД
(``domains.auth.service``). Здесь утилиты без доменных зависимостей.
"""

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerifyMismatchError

from app.config import settings

_password_hasher = PasswordHasher(
    time_cost=settings.argon2_time_cost,
    memory_cost=settings.argon2_memory_cost,
    parallelism=settings.argon2_parallelism,
)


def hash_password(password: str) -> str:
    """Argon2id-хэш пароля (параметры — из настроек)."""
    return _password_hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """Проверить пароль по Argon2id-хэшу; любая ошибка → False."""
    try:
        return _password_hasher.verify(password_hash, password)
    except (VerifyMismatchError, InvalidHashError, ValueError):
        return False


def create_access_token(user_id: uuid.UUID, role: str) -> str:
    """Выпустить access-JWT (sub, role, type=access, iat, exp, jti)."""
    now = datetime.now(UTC)
    expire = now + timedelta(minutes=settings.jwt_access_ttl_min)
    payload: dict[str, Any] = {
        "sub": str(user_id),
        "role": role,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int(expire.timestamp()),
        "jti": uuid.uuid4().hex,
    }
    return str(
        jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    )


def decode_token(token: str) -> dict[str, Any] | None:
    """Проверить подпись и срок access-JWT; вернуть payload или None."""
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            options={"require": ["exp", "sub", "type"]},
        )
    except jwt.PyJWTError:
        return None
    if payload.get("type") != "access":
        return None
    return dict(payload)
