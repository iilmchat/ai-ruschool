"""Контрактные тесты машиночитаемых кодов ошибок (KI-016, SPEC § 1)."""

from collections.abc import AsyncIterator
from typing import Any

from httpx import AsyncClient

from tests.helpers import (
    PASSWORD,
    auth,
    classroom_with_student,
    set_catalog_status,
    unique,
)


def _code(response: Any) -> Any:
    return response.json()["data"]


async def test_validation_error_code(client: AsyncClient) -> None:
    """422 валидации тела — data.code = validation_error."""
    response = await client.post("/api/v1/auth/register", json={"role": "teacher"})
    assert response.status_code == 422
    assert _code(response) == {"code": "validation_error"}


async def test_auth_error_codes(client: AsyncClient) -> None:
    """unauthorized / invalid_credentials / email_taken / refresh_invalid."""
    anonymous = await client.get("/api/v1/auth/me")
    assert anonymous.status_code == 401
    assert _code(anonymous) == {"code": "unauthorized"}

    email = f"{unique('errors')}@example.com"
    created = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "teacher",
            "email": email,
            "password": PASSWORD,
            "displayName": "Учитель",
        },
    )
    assert created.status_code == 201

    bad_login = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "wrong-password"},
    )
    assert bad_login.status_code == 401
    assert _code(bad_login) == {"code": "invalid_credentials"}

    duplicate = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "teacher",
            "email": email,
            "password": PASSWORD,
            "displayName": "Дубль",
        },
    )
    assert duplicate.status_code == 409
    assert _code(duplicate) == {"code": "email_taken"}

    client.cookies.clear()
    refresh = await client.post("/api/v1/auth/refresh")
    assert refresh.status_code == 401
    assert _code(refresh) == {"code": "refresh_invalid"}


async def test_forbidden_and_class_not_found(client: AsyncClient) -> None:
    """forbidden для роли и class_not_found для чужого/несуществующего класса."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]

    forbidden = await client.post(
        "/api/v1/classes",
        json={"grade": 6, "name": "Чужой"},
        headers=auth(student["accessToken"]),
    )
    assert forbidden.status_code == 403
    assert _code(forbidden) == {"code": "forbidden"}

    missing = await client.get(
        "/api/v1/classes/00000000-0000-0000-0000-000000000000/members",
        headers=auth(teacher["accessToken"]),
    )
    assert missing.status_code == 404
    assert _code(missing) == {"code": "class_not_found"}


async def test_attempt_error_codes(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """not_found / assignment_not_found / attempt_not_found / 404 route."""
    setup = await classroom_with_student(client)
    student_token = setup["student"]["accessToken"]
    teacher_token = setup["teacher"]["accessToken"]

    missing_lesson = await client.get(
        "/api/v1/lessons/no-such-lesson", headers=auth(student_token)
    )
    assert missing_lesson.status_code == 404
    assert _code(missing_lesson) == {"code": "not_found"}

    missing_assignment = await client.post(
        "/api/v1/attempts",
        json={
            "lessonId": "math-g1-u1-l01",
            "assignmentId": "00000000-0000-0000-0000-000000000000",
        },
        headers=auth(student_token),
    )
    assert missing_assignment.status_code == 404
    assert _code(missing_assignment) == {"code": "assignment_not_found"}

    missing_attempt = await client.get(
        "/api/v1/attempts/00000000-0000-0000-0000-000000000000",
        headers=auth(teacher_token),
    )
    assert missing_attempt.status_code == 404
    assert _code(missing_attempt) == {"code": "attempt_not_found"}

    missing_route = await client.get(
        "/api/v1/definitely-missing", headers=auth(student_token)
    )
    assert missing_route.status_code == 404
    assert _code(missing_route) == {"code": "not_found"}


async def test_lesson_not_published_code(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Draft-урок при старте попытки — lesson_not_published."""
    await set_catalog_status("draft")
    setup = await classroom_with_student(client)
    response = await client.post(
        "/api/v1/attempts",
        json={"lessonId": "math-g1-u1-l01"},
        headers=auth(setup["student"]["accessToken"]),
    )
    assert response.status_code == 404
    assert _code(response) == {"code": "lesson_not_published"}
