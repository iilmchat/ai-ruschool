"""Тесты прогресса и RLS на attempts/answers/progress (S-05, ADR-004)."""

import uuid
from collections.abc import AsyncIterator
from typing import Any

from httpx import AsyncClient
from sqlalchemy import func, select

from db.session import SessionLocal, db_context
from domains.attempts.models import Answer, Attempt
from domains.consent.models import ParentLink
from domains.progress.models import Progress
from tests.helpers import (
    auth,
    classroom_with_student,
    correct_answer,
    load_lesson,
    register_parent,
    register_student,
    register_teacher,
)

_LESSON = "math-g1-u1-l01"


async def _complete_attempt(client: AsyncClient, token: str) -> str:
    """Пройти попытку первыми двумя заданиями урока и вернуть id."""
    started = await client.post(
        "/api/v1/attempts",
        json={"lessonId": _LESSON},
        headers=auth(token),
    )
    assert started.status_code == 201, started.text
    attempt_id = started.json()["data"]["id"]
    lesson = load_lesson(_LESSON)
    answers = [correct_answer(exercise) for exercise in lesson["exercises"][:2]]
    submitted = await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"answers": answers},
        headers=auth(token),
    )
    assert submitted.status_code == 200, submitted.text
    finished = await client.post(
        f"/api/v1/attempts/{attempt_id}/finish", headers=auth(token)
    )
    assert finished.status_code == 200, finished.text
    return str(attempt_id)


async def _link(parent_id: str, student_id: str) -> None:
    async with db_context(None, "admin"):
        async with SessionLocal() as session:
            session.add(
                ParentLink(
                    parent_id=uuid.UUID(parent_id),
                    student_id=uuid.UUID(student_id),
                )
            )
            await session.commit()


async def _attempt_ids(user_id: str | None, role: str) -> set[str]:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            rows = (await session.execute(select(Attempt.id))).scalars().all()
            return {str(row) for row in rows}


async def _answer_count(user_id: str | None, role: str) -> int:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            return int(
                await session.scalar(
                    select(func.count()).select_from(Answer)
                )
                or 0
            )


async def _progress_pairs(user_id: str | None, role: str) -> set[tuple[str, str]]:
    async with db_context(user_id, role):
        async with SessionLocal() as session:
            rows = (
                await session.execute(
                    select(Progress.student_id, Progress.lesson_id)
                )
            ).all()
            return {(str(student), str(lesson)) for student, lesson in rows}


async def test_progress_visibility_and_bola(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Ученик/учитель/родитель видят прогресс; чужие — 403."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    student_token = student["accessToken"]
    teacher_token = setup["teacher"]["accessToken"]
    await _complete_attempt(client, student_token)

    mine = await client.get("/api/v1/progress/my", headers=auth(student_token))
    assert mine.status_code == 200
    assert mine.json()["data"]["items"][0]["attemptsCount"] == 1

    self_view = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(student_token),
    )
    assert self_view.status_code == 200

    by_teacher = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(teacher_token),
    )
    assert by_teacher.status_code == 200
    assert by_teacher.json()["data"]["total"] == 1

    stranger = await register_teacher(client)
    foreign_teacher = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(stranger["accessToken"]),
    )
    assert foreign_teacher.status_code == 403
    assert foreign_teacher.json()["data"] == {"code": "forbidden"}

    parent = await register_parent(client)
    await _link(parent["user"]["id"], student["user"]["id"])
    by_parent = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(parent["accessToken"]),
    )
    assert by_parent.status_code == 200

    unrelated_parent = await register_parent(client)
    foreign_parent = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(unrelated_parent["accessToken"]),
    )
    assert foreign_parent.status_code == 403

    other_student = await register_student(client, setup["classroom"]["inviteCode"])
    foreign_student = await client.get(
        f"/api/v1/progress/student/{student['user']['id']}",
        headers=auth(other_student["accessToken"]),
    )
    assert foreign_student.status_code == 403


async def test_rls_isolates_attempts_answers_progress(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """RLS: ученик/учитель видят своё, anonymous — пусто, admin — всё."""
    setup = await classroom_with_student(client)
    student = setup["student"]
    teacher = setup["teacher"]
    attempt_id = await _complete_attempt(client, student["accessToken"])

    assert await _attempt_ids(student["user"]["id"], "student") == {attempt_id}
    assert await _attempt_ids(teacher["user"]["id"], "teacher") == {attempt_id}
    assert await _attempt_ids(None, "anonymous") == set()
    assert await _attempt_ids(None, "admin") == {attempt_id}

    assert await _answer_count(student["user"]["id"], "student") == 2
    assert await _answer_count(teacher["user"]["id"], "teacher") == 2
    assert await _answer_count(None, "anonymous") == 0
    assert await _answer_count(None, "admin") == 2

    student_id = student["user"]["id"]
    assert len(await _progress_pairs(student_id, "student")) == 1
    assert len(await _progress_pairs(teacher["user"]["id"], "teacher")) == 1
    assert await _progress_pairs(None, "anonymous") == set()
    assert len(await _progress_pairs(None, "admin")) == 1

    other_teacher = await register_teacher(client)
    assert await _attempt_ids(other_teacher["user"]["id"], "teacher") == set()
    assert await _progress_pairs(other_teacher["user"]["id"], "teacher") == set()


async def test_teacher_cannot_use_progress_my(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """GET /progress/my доступен только ученику."""
    teacher = await register_teacher(client)
    response = await client.get(
        "/api/v1/progress/my", headers=auth(teacher["accessToken"])
    )
    assert response.status_code == 403
    assert response.json()["data"] == {"code": "forbidden"}


async def test_attempt_answers_are_batch_and_ordered(
    client: AsyncClient, catalog: AsyncIterator[None]
) -> None:
    """Батч сохраняет вердикты по каждому заданию; повторный ответ перезаписывает."""
    setup = await classroom_with_student(client)
    token = setup["student"]["accessToken"]
    started = await client.post(
        "/api/v1/attempts", json={"lessonId": _LESSON}, headers=auth(token)
    )
    attempt_id = started.json()["data"]["id"]
    lesson = load_lesson(_LESSON)
    first = lesson["exercises"][0]
    second = lesson["exercises"][1]
    payload: list[dict[str, Any]] = [correct_answer(first), correct_answer(second)]
    payload[1]["value"] = "999"
    response = await client.post(
        f"/api/v1/attempts/{attempt_id}/answers",
        json={"answers": payload},
        headers=auth(token),
    )
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert [item["exerciseId"] for item in items] == ["ex-01", "ex-02"]
    assert items[0]["verdict"] == "correct"
    assert items[1]["verdict"] == "incorrect"
