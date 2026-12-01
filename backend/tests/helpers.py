"""HTTP-хелперы тестов S-04: регистрация, классы, авторизация."""

import secrets
from typing import Any

from httpx import AsyncClient

PASSWORD = "test-pass-12345"


def unique(prefix: str) -> str:
    """Уникальный суффикс для email/login в пределах прогона."""
    return f"{prefix}-{secrets.token_hex(4)}"


def auth(token: str) -> dict[str, str]:
    """Заголовок Bearer-авторизации."""
    return {"Authorization": f"Bearer {token}"}


async def register_teacher(client: AsyncClient) -> dict[str, Any]:
    """Зарегистрировать учителя и вернуть data {accessToken, user}."""
    email = f"{unique('teacher')}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "teacher",
            "email": email,
            "password": PASSWORD,
            "displayName": "Тестовый учитель",
        },
    )
    assert response.status_code == 201, response.text
    return dict(response.json()["data"])


async def register_parent(client: AsyncClient) -> dict[str, Any]:
    """Зарегистрировать родителя."""
    email = f"{unique('parent')}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "parent",
            "email": email,
            "password": PASSWORD,
            "displayName": "Тестовый родитель",
        },
    )
    assert response.status_code == 201, response.text
    return dict(response.json()["data"])


async def create_class(
    client: AsyncClient, token: str, *, grade: int = 6, name: str = "6А"
) -> dict[str, Any]:
    """Создать класс учителем и вернуть data с inviteCode."""
    response = await client.post(
        "/api/v1/classes",
        json={"grade": grade, "name": name},
        headers=auth(token),
    )
    assert response.status_code == 201, response.text
    return dict(response.json()["data"])


async def register_student(
    client: AsyncClient,
    invite_code: str,
    *,
    login: str | None = None,
    age_group: str = "adult",
) -> dict[str, Any]:
    """Зарегистрировать ученика по инвайт-коду."""
    student_login = login or unique("student").replace("-", "")[:24]
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "student",
            "login": student_login,
            "inviteCode": invite_code,
            "password": PASSWORD,
            "displayName": "Тестовый ученик",
            "ageGroup": age_group,
        },
    )
    assert response.status_code == 201, response.text
    payload = dict(response.json()["data"])
    payload["login"] = student_login
    return payload


async def login_student(
    client: AsyncClient, invite_code: str, login: str
) -> Any:
    """Войти учеником по инвайт-коду + логину."""
    return await client.post(
        "/api/v1/auth/login",
        json={
            "login": login,
            "inviteCode": invite_code,
            "password": PASSWORD,
        },
    )
