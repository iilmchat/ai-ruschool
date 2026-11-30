"""API-тесты POST /api/v1/lessons/{id}/check на примере урока S-02."""

from collections.abc import AsyncIterator

import pytest
from httpx import AsyncClient
from sqlalchemy import delete

from db.session import engine
from domains.content.import_lessons import import_lessons, lesson_row_id
from domains.content.orm import lessons
from domains.content.schema import CONTENT_ROOT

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


def _url(lesson_id: str) -> str:
    """URL проверки задания урока."""
    return f"/api/v1/lessons/{lesson_id}/check"


async def test_check_numeric_correct(client: AsyncClient, published_lesson: str) -> None:
    """Верный числовой ответ — correct, ответ не раскрывается в /check."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-02", "type": "numeric_input", "value": "5"},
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
    client: AsyncClient, published_lesson: str
) -> None:
    """Неверный ответ — incorrect без правильного ответа в теле."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-02", "type": "numeric_input", "value": "6"},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["verdict"] == "incorrect"
    assert data["score"] == 0.0
    assert data["correctAnswer"] is None
    assert "5" not in data["feedback"]


async def test_check_choice_and_partial_ordering(
    client: AsyncClient, published_lesson: str
) -> None:
    """Одиночный выбор и частичный порядок работают через API."""
    choice = await client.post(
        _url(published_lesson),
        json={"exerciseId": "ex-01", "type": "single_choice", "selectedIndex": 2},
    )
    assert choice.json()["data"]["verdict"] == "correct"

    ordering = await client.post(
        _url("lesson-01"),
        json={"exerciseId": "ex-03", "type": "ordering", "order": ["1", "3", "8", "5"]},
    )
    assert ordering.json()["data"]["verdict"] == "partial"
    assert ordering.json()["data"]["score"] == 1.0


async def test_check_hints_reduce_score(client: AsyncClient, published_lesson: str) -> None:
    """hintsUsed снижает балл на 25 % за подсказку."""
    response = await client.post(
        _url(published_lesson),
        json={
            "exerciseId": "ex-02",
            "type": "numeric_input",
            "value": "5",
            "hintsUsed": 1,
        },
    )
    assert response.json()["data"]["score"] == 0.75


async def test_check_manual_review(client: AsyncClient, published_lesson: str) -> None:
    """manual_review из домашки не оценивается автоматически."""
    response = await client.post(
        _url(published_lesson),
        json={"exerciseId": "hw-04", "type": "manual_review"},
    )
    data = response.json()["data"]
    assert data["verdict"] == "manual_review"
    assert data["score"] == 0.0
    assert data["maxScore"] == 3


async def test_check_unknown_lesson_and_exercise_404(
    client: AsyncClient, published_lesson: str
) -> None:
    """Неизвестный урок/задание — 404 в едином конверте ошибок."""
    missing_lesson = await client.post(
        _url("no-such-lesson"), json={"exerciseId": "ex-01"}
    )
    assert missing_lesson.status_code == 404
    body = missing_lesson.json()
    assert body["success"] is False
    assert body["data"] is None
    assert body["message"]

    missing_exercise = await client.post(
        _url(published_lesson), json={"exerciseId": "ex-99"}
    )
    assert missing_exercise.status_code == 404
    assert missing_exercise.json()["success"] is False


async def test_invalid_request_is_enveloped(client: AsyncClient) -> None:
    """Ошибка валидации тела (422) приходит в едином конверте."""
    response = await client.post(_url("math-g1-u1-l01"), json={})
    assert response.status_code == 422
    body = response.json()
    assert body["success"] is False
    assert body["data"] is None
    assert body["message"]


async def test_unpublished_lesson_is_not_available(client: AsyncClient) -> None:
    """Урок в статусе draft не отдаётся для проверки."""
    await engine.dispose()
    await import_lessons(CONTENT_ROOT, "draft", engine)
    try:
        response = await client.post(
            _url("math-g1-u1-l01"),
            json={"exerciseId": "ex-02", "type": "numeric_input", "value": "5"},
        )
    finally:
        async with engine.begin() as connection:
            await connection.execute(delete(lessons).where(lessons.c.id == _LESSON_ID))
        await engine.dispose()
    assert response.status_code == 404
