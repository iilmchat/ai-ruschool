"""API-тесты уроков: RBAC, consent enforcement и скрытие ответов (S-03/S-04)."""

import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import AsyncClient
from sqlalchemy import delete

from db.session import SessionLocal, db_context, engine
from domains.consent.models import ParentLink
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT
from tests.helpers import (
    auth,
    create_class,
    register_parent,
    register_student,
    register_teacher,
)

_LESSON_ID = lesson_row_id("math-g1-u1-l01")


@pytest.fixture
async def published_lesson() -> AsyncIterator[str]:
    """Импортировать пример урока как published и убрать строку после теста."""
    # Пул мог остаться от предыдущего event loop — начинаем с чистого.
    await engine.dispose()
    await import_lessons(CONTENT_ROOT, "published", engine)
    try:
        yield str(_LESSON_ID)
    finally:
        async with engine.begin() as connection:
            await connection.execute(delete(lessons).where(lessons.c.id == _LESSON_ID))
        await engine.dispose()


@pytest.fixture
async def auths(client: AsyncClient) -> dict[str, Any]:
    """Учитель с классом и взрослый ученик этого класса (consent не требуется)."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(client, classroom["inviteCode"])
    return {
        "teacher": auth(teacher["accessToken"]),
        "student": auth(student["accessToken"]),
        "classId": classroom["id"],
    }


def _url(lesson_id: str) -> str:
    """URL проверки задания урока."""
    return f"/api/v1/lessons/{lesson_id}/check"


async def test_check_numeric_correct(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """Верный числовой ответ — correct, ответ не раскрывается в /check."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-02", "type": "numeric_input", "value": "5"},
        headers=auths["student"],
    )
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["message"] is None
    assert body["data"]["verdict"] == "correct"
    assert body["data"]["score"] == 1.0
    assert body["data"]["maxScore"] == 1
    assert body["data"]["correctAnswer"] is None


async def test_check_incorrect_does_not_reveal_answer(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """Неверный ответ — incorrect без правильного ответа в теле."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-02", "type": "numeric_input", "value": "6"},
        headers=auths["student"],
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["verdict"] == "incorrect"
    assert data["score"] == 0.0
    assert data["correctAnswer"] is None
    assert "5" not in data["feedback"]


async def test_check_choice_and_partial_ordering(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """Одиночный выбор и частичный порядок работают через API."""
    choice = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-01", "type": "single_choice", "selectedIndex": 2},
        headers=auths["student"],
    )
    assert choice.json()["data"]["verdict"] == "correct"

    ordering = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-03", "type": "ordering", "order": ["1", "3", "8", "5"]},
        headers=auths["student"],
    )
    assert ordering.json()["data"]["verdict"] == "partial"
    assert ordering.json()["data"]["score"] == 1.0


async def test_check_hints_reduce_score(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """hintsUsed снижает балл на 25 % за подсказку."""
    response = await client.post(
        _url(published_lesson),
        json={
            "exerciseId": "ex-02",
            "type": "numeric_input",
            "value": "5",
            "hintsUsed": 1,
        },
        headers=auths["student"],
    )
    assert response.json()["data"]["score"] == 0.75


async def test_check_manual_review(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """manual_review из домашки не оценивается автоматически."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "hw-04", "type": "manual_review"},
        headers=auths["student"],
    )
    data = response.json()["data"]
    assert data["verdict"] == "manual_review"
    assert data["score"] == 0.0
    assert data["maxScore"] == 3


async def test_check_unknown_lesson_and_exercise_404(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """Неизвестный урок/задание — 404 в едином конверте ошибок."""
    missing_lesson = await client.post(
        _url("no-such-lesson"),
        json={"exerciseId": "ex-01"},
        headers=auths["student"],
    )
    assert missing_lesson.status_code == 404
    body = missing_lesson.json()
    assert body["success"] is False
    assert body["data"] == {"code": "not_found"}
    assert body["message"]

    missing_exercise = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-99"},
        headers=auths["student"],
    )
    assert missing_exercise.status_code == 404
    assert missing_exercise.json()["success"] is False


async def test_check_requires_authentication(
    client: AsyncClient, published_lesson: str
) -> None:
    """Без access-токена /check недоступен (401)."""
    response = await client.post(
        _url(published_lesson), json={"exerciseId": "ex-01"}
    )
    assert response.status_code == 401


async def test_invalid_request_is_enveloped(
    client: AsyncClient, auths: dict[str, Any]
) -> None:
    """Ошибка валидации тела (422) приходит в едином конверте."""
    response = await client.post(
        _url("math-g1-u1-l01"), json={}, headers=auths["student"]
    )
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["data"] == {"code": "validation_error"}
    assert body["message"]


async def test_unpublished_lesson_is_not_available(
    client: AsyncClient, auths: dict[str, Any]
) -> None:
    """Draft не отдаётся ученику, но доступен учителю."""
    await engine.dispose()
    await import_lessons(CONTENT_ROOT, "draft", engine)
    try:
        student = await client.post(
            _url("math-g1-u1-l01"),
            json={"exerciseId": "ex-02", "type": "numeric_input", "value": "5"},
            headers=auths["student"],
        )
        assert student.status_code == 404

        teacher = await client.post(
            _url("math-g1-u1-l01"),
            json={"exerciseId": "ex-02", "type": "numeric_input", "value": "5"},
            headers=auths["teacher"],
        )
        assert teacher.status_code == 200
        assert teacher.json()["data"]["verdict"] == "correct"
    finally:
        async with engine.begin() as connection:
            await connection.execute(delete(lessons).where(lessons.c.id == _LESSON_ID))
        await engine.dispose()


async def test_get_lesson_hides_answers(
    client: AsyncClient, published_lesson: str, auths: dict[str, Any]
) -> None:
    """GET /lessons/{id} отдаёт урок без check/solutionSteps; без токена — 401."""
    response = await client.get(
        f"/api/v1/lessons/{published_lesson}", headers=auths["student"]
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["status"] == "published"
    for exercise in data["content"]["exercises"] + data["content"].get("homework", []):
        assert "check" not in exercise
        assert "solutionSteps" not in exercise

    anonymous = await client.get(f"/api/v1/lessons/{published_lesson}")
    assert anonymous.status_code == 401


async def test_consent_enforcement_blocks_and_unblocks_tasks(
    client: AsyncClient, published_lesson: str
) -> None:
    """Teen-ученик без согласия получает 403 на задания; после согласия — 200."""
    teacher = await register_teacher(client)
    classroom = await create_class(client, teacher["accessToken"])
    student = await register_student(
        client, classroom["inviteCode"], age_group="teen"
    )
    headers = auth(student["accessToken"])
    payload = {"exerciseId": "ex-02", "type": "numeric_input", "value": "5"}

    blocked = await client.post(_url(published_lesson), json=payload, headers=headers)
    assert blocked.status_code == 403
    assert "соглас" in blocked.json()["message"].lower()

    parent = await register_parent(client)
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                ParentLink(
                    parent_id=uuid.UUID(parent["user"]["id"]),
                    student_id=uuid.UUID(student["user"]["id"]),
                )
            )
            await session.commit()

    granted = await client.post(
        "/api/v1/consents",
        json={
            "studentId": student["user"]["id"],
            "scope": "personal_data",
        },
        headers=auth(parent["accessToken"]),
    )
    assert granted.status_code == 201, granted.text

    allowed = await client.post(_url(published_lesson), json=payload, headers=headers)
    assert allowed.status_code == 200
    assert allowed.json()["data"]["verdict"] == "correct"

    revoked = await client.post(
        "/api/v1/consents/revoke",
        json={
            "studentId": student["user"]["id"],
            "scope": "personal_data",
        },
        headers=auth(parent["accessToken"]),
    )
    assert revoked.status_code == 200
    blocked_again = await client.post(
        _url(published_lesson), json=payload, headers=headers
    )
    assert blocked_again.status_code == 403
