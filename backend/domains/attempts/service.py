"""Бизнес-логика попыток: старт, батч ответов, finish, раскрытие ответов (S-05).

Вердикт выносит только engine (ADR-003). ``correctAnswer``/``solutionSteps``
раскрываются исключительно после ``finish``; до этого API отдаёт ``null``.
"""

import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from typing import Any

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import (
    attempt_not_found,
    conflict,
    forbidden,
    not_found,
    unprocessable,
)
from db.session import SessionLocal, db_context
from domains.assignments import service as assignments_svc
from domains.attempts.models import Answer as AnswerRow
from domains.attempts.models import Attempt
from domains.attempts.schemas import AnswerItem
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.consent.service import ensure_processing_allowed
from domains.content.models import Exercise
from domains.content.service import find_exercise, load_lesson_row
from domains.progress import service as progress_svc
from domains.sandbox.checker import check_code
from domains.sandbox.service import SandboxClient
from engine import Answer as EngineAnswer
from engine import CorrectAnswer, Verdict, check
from engine.service import feedback_for


@dataclass(frozen=True)
class AnswerResult:
    """Результат по одному заданию попытки."""

    exercise_id: str
    verdict: str
    score: float
    max_score: int
    hints_used: int
    feedback: str
    payload: dict[str, Any]
    correct_answer: CorrectAnswer
    solution_steps: list[str]


@dataclass(frozen=True)
class AttemptResult:
    """Полный результат попытки для API."""

    attempt: Attempt
    answers: list[AnswerResult]
    total_score: float
    max_score: int


def _now() -> datetime:
    return datetime.now(UTC)


def _engine_answer(item: AnswerItem) -> EngineAnswer:
    return EngineAnswer(
        value=item.value,
        selectedIndex=item.selected_index,
        selectedIndexes=item.selected_indexes,
        order=item.order,
        pairs=item.pairs,
        numerator=item.numerator,
        denominator=item.denominator,
        code=item.code,
    )


def _subject(content: dict[str, Any]) -> str:
    raw = content.get("subject")
    return raw if isinstance(raw, str) else "math"


def _parse_exercise(raw: dict[str, Any]) -> Exercise:
    try:
        return Exercise.model_validate(raw)
    except ValidationError as exc:
        raise unprocessable("Некорректная конфигурация задания в уроке") from exc


async def _exists_privileged(attempt_id: uuid.UUID) -> bool:
    """Проверить существование попытки без RLS (для 403 vs 404)."""
    async with db_context(None, "admin"):
        async with SessionLocal() as admin_session:
            found = await admin_session.scalar(
                select(Attempt.id).where(Attempt.id == attempt_id)
            )
            return found is not None


async def _load(session: AsyncSession, attempt_id: uuid.UUID) -> Attempt:
    attempt = await session.get(Attempt, attempt_id)
    if attempt is None:
        # RLS скрывает чужую попытку: отличаем «нет доступа» от «не существует».
        if await _exists_privileged(attempt_id):
            raise forbidden("Нет доступа к этой попытке")
        raise attempt_not_found("Попытка не найдена")
    return attempt


def ensure_owner(user: User, attempt: Attempt) -> None:
    """403, если попытка принадлежит другому ученику (admin проходит)."""
    if user.role != "admin" and attempt.student_id != user.id:
        raise forbidden("Попытка принадлежит другому ученику")


async def ensure_can_view(
    session: AsyncSession, user: User, attempt: Attempt
) -> None:
    """Owner, admin или учитель класса, где состоит ученик."""
    if user.role == "admin" or attempt.student_id == user.id:
        return
    if user.role == "teacher" and await classes_svc.teacher_owns_student(
        session, user.id, attempt.student_id
    ):
        return
    raise forbidden("Нет доступа к этой попытке")


async def create_attempt(
    session: AsyncSession,
    student: User,
    *,
    lesson_id: str,
    assignment_id: uuid.UUID | None,
) -> Attempt:
    """Начать попытку: урок опубликован, согласие есть, назначение своё."""
    await ensure_processing_allowed(session, student)
    lesson = await load_lesson_row(
        session,
        lesson_id,
        allow_unpublished=False,
        not_published_code="lesson_not_published",
    )
    if assignment_id is not None:
        assignment = await assignments_svc.get_assignment(session, assignment_id)
        await assignments_svc.ensure_student_member(
            session, student.id, assignment.class_id
        )
        if assignment.lesson_id != lesson["id"]:
            raise unprocessable("Назначение относится к другому уроку")
    attempt = Attempt(
        student_id=student.id,
        lesson_id=lesson["id"],
        assignment_id=assignment_id,
        status="in_progress",
        started_at=_now(),
    )
    session.add(attempt)
    await session.flush()
    return attempt


async def submit_answers(
    session: AsyncSession,
    student: User,
    attempt_id: uuid.UUID,
    items: list[AnswerItem],
    sandbox_client: SandboxClient,
) -> list[Verdict]:
    """Проверить батч ответов engine и сохранить вердикты."""
    attempt = await _load(session, attempt_id)
    ensure_owner(student, attempt)
    if attempt.status != "in_progress":
        raise conflict("Попытка уже завершена")
    lesson = await load_lesson_row(session, str(attempt.lesson_id))
    content: dict[str, Any] = lesson["content_json"]
    subject = _subject(content)

    verdicts: list[Verdict] = []
    for item in items:
        raw = find_exercise(content, item.exercise_id)
        if raw is None:
            raise not_found(f"Задание {item.exercise_id} не найдено в уроке")
        exercise = _parse_exercise(raw)
        if exercise.check.kind == "code":
            code = item.code
            if code is not None and (
                len(code.encode("utf-8")) > settings.sandbox_max_code_bytes
            ):
                raise unprocessable("Код больше 20 КБ")
            verdict = await check_code(
                exercise,
                _engine_answer(item),
                sandbox_client,
                hints_used=item.hints_used,
            )
        else:
            verdict = check(
                exercise,
                _engine_answer(item),
                hints_used=item.hints_used,
                subject=subject,
            )
        payload = item.model_dump(by_alias=True, exclude_none=True)
        statement = (
            insert(AnswerRow)
            .values(
                attempt_id=attempt.id,
                exercise_id=item.exercise_id,
                payload=payload,
                verdict=verdict.verdict,
                score=verdict.score,
                hints_used=item.hints_used,
            )
            .on_conflict_do_update(
                index_elements=[AnswerRow.attempt_id, AnswerRow.exercise_id],
                set_={
                    "payload": payload,
                    "verdict": verdict.verdict,
                    "score": verdict.score,
                    "hints_used": item.hints_used,
                    "updated_at": func.now(),
                },
            )
        )
        await session.execute(statement)
        verdicts.append(verdict)
    await session.flush()
    return verdicts


def _answer_result(
    row: AnswerRow, content: dict[str, Any], *, reveal: bool
) -> AnswerResult:
    raw = find_exercise(content, row.exercise_id)
    feedback = ""
    max_score = 0
    correct_answer: CorrectAnswer = None
    solution_steps: list[str] = []
    if raw is not None:
        exercise = _parse_exercise(raw)
        subject = _subject(content)
        if exercise.check.kind == "code":
            max_score = exercise.points
            feedback = feedback_for(row.verdict)
            if reveal:
                correct_answer = [
                    test.expectedStdout
                    for test in (exercise.check.tests or [])
                ]
                raw_steps = raw.get("solutionSteps", [])
                if isinstance(raw_steps, list):
                    solution_steps = [str(step) for step in raw_steps]
        else:
            verdict = check(
                exercise,
                EngineAnswer.from_raw(row.payload),
                hints_used=row.hints_used,
                subject=subject,
                reveal_answer=reveal,
            )
            feedback = verdict.feedback
            max_score = verdict.maxScore
            correct_answer = verdict.correctAnswer
            raw_steps = raw.get("solutionSteps", [])
            if reveal and isinstance(raw_steps, list):
                solution_steps = [str(step) for step in raw_steps]
    return AnswerResult(
        exercise_id=row.exercise_id,
        verdict=row.verdict,
        score=float(row.score),
        max_score=max_score,
        hints_used=row.hints_used,
        feedback=feedback,
        payload=row.payload,
        correct_answer=correct_answer,
        solution_steps=solution_steps,
    )


async def build_result(
    session: AsyncSession, attempt: Attempt, *, reveal: bool
) -> AttemptResult:
    """Собрать результат попытки (ответы, сумма, максимум)."""
    rows = (
        await session.execute(
            select(AnswerRow)
            .where(AnswerRow.attempt_id == attempt.id)
            .order_by(AnswerRow.exercise_id)
        )
    ).scalars()
    answers_rows = list(rows)
    lesson = await load_lesson_row(session, str(attempt.lesson_id))
    content: dict[str, Any] = lesson["content_json"]
    answers = [
        _answer_result(row, content, reveal=reveal) for row in answers_rows
    ]
    total = round(sum(item.score for item in answers), 2)
    maximum = sum(item.max_score for item in answers)
    return AttemptResult(
        attempt=attempt,
        answers=answers,
        total_score=total,
        max_score=maximum,
    )


async def finish_attempt(
    session: AsyncSession, student: User, attempt_id: uuid.UUID
) -> AttemptResult:
    """Завершить попытку, посчитать балл и обновить прогресс (EMA)."""
    attempt = await _load(session, attempt_id)
    ensure_owner(student, attempt)
    if attempt.status == "finished":
        return await build_result(session, attempt, reveal=True)

    result = await build_result(session, attempt, reveal=True)
    ratio = result.total_score / result.max_score if result.max_score else 0.0
    attempt.score = Decimal(str(result.total_score))
    attempt.status = "finished"
    attempt.finished_at = _now()
    await progress_svc.record_attempt(
        session, attempt.student_id, attempt.lesson_id, ratio
    )
    await session.flush()
    await session.refresh(attempt)
    return result


async def get_attempt_result(
    session: AsyncSession, user: User, attempt_id: uuid.UUID
) -> AttemptResult:
    """Результат попытки для owner/teacher/admin; ответы — только после finish."""
    attempt = await _load(session, attempt_id)
    await ensure_can_view(session, user, attempt)
    return await build_result(
        session, attempt, reveal=attempt.status == "finished"
    )


async def get_attempt_for_student(
    session: AsyncSession, student: User, attempt_id: uuid.UUID
) -> Attempt:
    """Попытка ученика (403 на чужую, 404 на несуществующую)."""
    attempt = await _load(session, attempt_id)
    ensure_owner(student, attempt)
    return attempt
