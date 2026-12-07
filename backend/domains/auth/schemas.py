"""DTO домена auth: camelCase JSON (SPEC § 2)."""

from datetime import datetime
from typing import Literal

from pydantic import EmailStr, Field

from app.base import CamelModel
from domains.auth.models import User

Role = Literal["student", "teacher", "parent", "admin", "auditor"]
AgeGroup = Literal["child", "teen", "adult", "unknown"]


class RegisterIn(CamelModel):
    """Регистрация: staff/parent — email+пароль, ученик — логин+инвайт-код."""

    role: Role = "teacher"
    email: EmailStr | None = None
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=120)
    login: str | None = Field(
        default=None,
        min_length=3,
        max_length=32,
        pattern=r"^[a-z0-9][a-z0-9._-]*$",
    )
    invite_code: str | None = Field(default=None, min_length=4, max_length=16)
    age_group: AgeGroup | None = None


class LoginIn(CamelModel):
    """Вход: email+пароль (staff/parent) или инвайт-код+логин+пароль (ученик)."""

    email: EmailStr | None = None
    login: str | None = Field(default=None, min_length=3, max_length=32)
    invite_code: str | None = Field(default=None, min_length=4, max_length=16)
    password: str = Field(min_length=1, max_length=128)


class UserOut(CamelModel):
    """Профиль пользователя без секретов и хэшей."""

    id: str
    role: str
    display_name: str
    email: EmailStr | None
    login: str | None
    age_group: str
    created_at: datetime


class AuthOut(CamelModel):
    """Результат входа/регистрации: access-токен и профиль."""

    access_token: str
    token_type: str = "Bearer"
    user: UserOut


class TokenOut(CamelModel):
    """Новый access-токен после ротации refresh."""

    access_token: str
    token_type: str = "Bearer"


class RoleUpdateIn(CamelModel):
    """Смена роли администратором."""

    role: Role


def user_out(user: User) -> UserOut:
    """ORM → DTO профиля."""
    return UserOut(
        id=str(user.id),
        role=user.role,
        display_name=user.display_name,
        email=user.email,
        login=user.login,
        age_group=user.age_group,
        created_at=user.created_at,
    )
