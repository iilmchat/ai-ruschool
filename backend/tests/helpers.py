"""HTTP-хелперы тестов: регистрация, классы, авторизация, контент (S-04/S-05)."""

import json
import secrets
from typing import Any

from httpx import AsyncClient
from sqlalchemy import delete, update

from db.session import engine
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT
from domains.content.validate import iter_lesson_files

PASSWORD = "test-pass-12345"

#: Минимальный валидный PNG (сигнатура + данные) для multipart-тестов.
PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"0" * 64
#: Минимальный валидный PDF для multipart-тестов.
PDF_BYTES = b"%PDF-1.4\n" + b"0" * 64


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


async def register_admin(client: AsyncClient) -> dict[str, Any]:
    """Зарегистрировать администратора (dev: регистрация admin разрешена)."""
    email = f"{unique('admin')}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "admin",
            "email": email,
            "password": PASSWORD,
            "displayName": "Тестовый админ",
        },
    )
    assert response.status_code == 201, response.text
    return dict(response.json()["data"])


async def register_auditor(client: AsyncClient) -> dict[str, Any]:
    """Зарегистрировать auditor (dev: регистрация auditor разрешена)."""
    email = f"{unique('auditor')}@example.com"
    response = await client.post(
        "/api/v1/auth/register",
        json={
            "role": "auditor",
            "email": email,
            "password": PASSWORD,
            "displayName": "Тестовый аудитор",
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


def load_lesson(lesson_id: str) -> dict[str, Any]:
    """Прочитать JSON урока из content/ по стабильному id."""
    for path in iter_lesson_files(CONTENT_ROOT):
        data: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
        if data.get("id") == lesson_id:
            return data
    raise KeyError(lesson_id)


def _all_lesson_ids() -> list[object]:
    return [
        lesson_row_id(str(json.loads(path.read_text(encoding="utf-8"))["id"]))
        for path in iter_lesson_files(CONTENT_ROOT)
    ]


async def import_catalog(status: str = "published") -> None:
    """Импортировать весь контент (one-shot вне session-фикстуры)."""
    await engine.dispose()
    await import_lessons(CONTENT_ROOT, status, engine)


async def set_catalog_status(status: str) -> None:
    """Переключить статус всех уроков без повторного импорта (S-23d)."""
    if status not in {"draft", "review", "published"}:
        raise ValueError(f"Недопустимый статус: {status}")
    await engine.dispose()
    async with engine.begin() as connection:
        await connection.execute(update(lessons).values(status=status))
    await engine.dispose()


async def cleanup_catalog() -> None:
    """Удалить импортированные уроки и закрыть пул event loop теста."""
    ids = _all_lesson_ids()
    async with engine.begin() as connection:
        await connection.execute(delete(lessons).where(lessons.c.id.in_(ids)))
    await engine.dispose()


async def classroom_with_student(client: AsyncClient) -> dict[str, Any]:
    """Учитель с классом и взрослый ученик (consent не требуется)."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(client, classroom["inviteCode"])
    return {"teacher": teacher, "classroom": classroom, "student": student}


async def upload_submission(
    client: AsyncClient,
    token: str,
    *,
    attempt_id: str | None = None,
    exercise_id: str | None = None,
    filename: str = "work.png",
    content: bytes | None = None,
    mime: str = "image/png",
) -> Any:
    """Загрузить решение через multipart (по умолчанию валидный PNG)."""
    data: dict[str, str] = {}
    if attempt_id is not None:
        data["attemptId"] = attempt_id
    if exercise_id is not None:
        data["exerciseId"] = exercise_id
    body = content if content is not None else PNG_BYTES
    return await client.post(
        "/api/v1/submissions",
        files={"file": (filename, body, mime)},
        data=data,
        headers=auth(token),
    )


def correct_answer(exercise: dict[str, Any]) -> dict[str, Any]:
    """Собрать корректный ответ по check-спецификации задания."""
    check = exercise["check"]
    kind = check["kind"]
    payload: dict[str, Any] = {
        "exerciseId": exercise["id"],
        "type": exercise["type"],
    }
    if kind == "choice":
        payload["selectedIndex"] = check["correctIndex"]
    elif kind == "choice_set":
        payload["selectedIndexes"] = list(check["correctIndexes"])
    elif kind == "numeric":
        payload["value"] = str(check["value"])
    elif kind == "fraction":
        payload["numerator"] = check["numerator"]
        payload["denominator"] = check["denominator"]
    elif kind == "order":
        payload["order"] = list(check["correctOrder"])
    elif kind == "matching":
        payload["pairs"] = [list(pair) for pair in check["correctPairs"]]
    elif kind == "text":
        payload["value"] = check["accepted"][0]
    return payload

