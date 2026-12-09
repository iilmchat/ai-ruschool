"""Роутер /api/v1/attempts (SPEC § 2, S-05): старт, ответы, finish, результат.

RBAC: старт/ответы/finish — только ученик-владелец; чтение — owner, учитель его
класса или admin. Раскрытие правильных ответов — только после finish.
"""

import uuid
from datetime import datetime
from typing import Annotated, Any

from fastapi import APIRouter, Depends, Request, status
from redis.asyncio import Redis

from app.base import CamelModel
from app.config import settings
from app.deps import CurrentUser, DbSession, require_role
from app.errors import internal_error
from app.ratelimit import enforce_rate_limit
from app.schemas import Envelope
from domains.attempts import service as attempts_svc
from domains.attempts.schemas import AnswersIn
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.content.service import load_lesson_row
from domains.sandbox.deps import SandboxDep

router = APIRouter(prefix="/api/v1/attempts", tags=["attempts"])

StudentOnly = Annotated[User, Depends(require_role("student"))]


def _redis(request: Request) -> Redis:
    client: Redis | None = getattr(request.app.state, "redis", None)
    if client is None:
        raise internal_error("Redis недоступен")
    return client


class AttemptStartIn(CamelModel):
    """Старт попытки: урок и опциональное назначение."""

    lesson_id: str
    assignment_id: uuid.UUID | None = None


class AttemptStartOut(CamelModel):
    """Созданная попытка."""

    id: str
    lesson_id: str
    lesson_slug: str
    lesson_title: str
    assignment_id: str | None
    status: str
    started_at: datetime


class AnswerVerdictOut(CamelModel):
    """Вердикт по одному ответу в батче (без правильного ответа)."""

    exercise_id: str
    verdict: str
    score: float
    max_score: int
    feedback: str
    correct_answer: Any = None


class AnswersOut(CamelModel):
    """Результат проверки батча ответов."""

    attempt_id: str
    items: list[AnswerVerdictOut]
    total: int


class AttemptAnswerOut(CamelModel):
    """Сохранённый ответ попытки; ответы раскрываются после finish."""

    exercise_id: str
    verdict: str
    score: float
    max_score: int
    hints_used: int
    feedback: str
    payload: dict[str, Any]
    correct_answer: Any = None
    solution_steps: list[str]


class AttemptOut(CamelModel):
    """Полный результат попытки."""

    id: str
    student_id: str
    lesson_id: str
    lesson_slug: str
    lesson_title: str
    assignment_id: str | None
    status: str
    score: float
    max_score: int
    started_at: datetime
    finished_at: datetime | None
    answers: list[AttemptAnswerOut]


async def _attempt_out(
    session: DbSession, result: attempts_svc.AttemptResult
) -> AttemptOut:
    lesson = await load_lesson_row(session, str(result.attempt.lesson_id))
    return AttemptOut(
        id=str(result.attempt.id),
        student_id=str(result.attempt.student_id),
        lesson_id=str(result.attempt.lesson_id),
        lesson_slug=lesson["slug"],
        lesson_title=lesson["title"],
        assignment_id=(
            str(result.attempt.assignment_id)
            if result.attempt.assignment_id is not None
            else None
        ),
        status=result.attempt.status,
        score=result.total_score,
        max_score=result.max_score,
        started_at=result.attempt.started_at,
        finished_at=result.attempt.finished_at,
        answers=[
            AttemptAnswerOut(
                exercise_id=item.exercise_id,
                verdict=item.verdict,
                score=item.score,
                max_score=item.max_score,
                hints_used=item.hints_used,
                feedback=item.feedback,
                payload=item.payload,
                correct_answer=item.correct_answer,
                solution_steps=item.solution_steps,
            )
            for item in result.answers
        ],
    )


@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=Envelope[AttemptStartOut]
)
async def start_attempt(
    payload: AttemptStartIn, student: StudentOnly, session: DbSession
) -> Envelope[AttemptStartOut]:
    """Начать попытку по опубликованному уроку (consent enforcement)."""
    attempt = await attempts_svc.create_attempt(
        session,
        student,
        lesson_id=payload.lesson_id,
        assignment_id=payload.assignment_id,
    )
    lesson = await load_lesson_row(session, str(attempt.lesson_id))
    await audit_svc.record(
        session,
        student,
        "attempts.start",
        target=f"attempt:{attempt.id}",
        meta={"lesson": lesson["slug"], "assignment": str(payload.assignment_id)},
    )
    return Envelope(
        data=AttemptStartOut(
            id=str(attempt.id),
            lesson_id=str(attempt.lesson_id),
            lesson_slug=lesson["slug"],
            lesson_title=lesson["title"],
            assignment_id=(
                str(attempt.assignment_id)
                if attempt.assignment_id is not None
                else None
            ),
            status=attempt.status,
            started_at=attempt.started_at,
        )
    )


@router.post("/{attempt_id}/answers", response_model=Envelope[AnswersOut])
async def submit_answers(
    attempt_id: uuid.UUID,
    payload: AnswersIn,
    request: Request,
    student: StudentOnly,
    session: DbSession,
    sandbox: SandboxDep,
) -> Envelope[AnswersOut]:
    """Проверить батч ответов engine и сохранить вердикты (owner only)."""
    if any(item.code is not None for item in payload.answers):
        await enforce_rate_limit(
            _redis(request),
            f"sandbox:student:{student.id}",
            settings.ratelimit_sandbox_student_limit,
            settings.ratelimit_sandbox_student_window_s,
        )
    verdicts = await attempts_svc.submit_answers(
        session, student, attempt_id, payload.answers, sandbox
    )
    await audit_svc.record(
        session,
        student,
        "attempts.answers",
        target=f"attempt:{attempt_id}",
        meta={"count": len(verdicts)},
    )
    items = [
        AnswerVerdictOut(
            exercise_id=item.exercise_id,
            verdict=verdict.verdict,
            score=verdict.score,
            max_score=verdict.maxScore,
            feedback=verdict.feedback,
            correct_answer=verdict.correctAnswer,
        )
        for item, verdict in zip(payload.answers, verdicts, strict=True)
    ]
    return Envelope(
        data=AnswersOut(
            attempt_id=str(attempt_id), items=items, total=len(items)
        )
    )


@router.post("/{attempt_id}/finish", response_model=Envelope[AttemptOut])
async def finish_attempt(
    attempt_id: uuid.UUID, student: StudentOnly, session: DbSession
) -> Envelope[AttemptOut]:
    """Завершить попытку: сумма баллов, прогресс и раскрытие ответов."""
    result = await attempts_svc.finish_attempt(session, student, attempt_id)
    await audit_svc.record(
        session,
        student,
        "attempts.finish",
        target=f"attempt:{attempt_id}",
        meta={"score": result.total_score, "max": result.max_score},
    )
    return Envelope(data=await _attempt_out(session, result))


@router.get("/{attempt_id}", response_model=Envelope[AttemptOut])
async def get_attempt(
    attempt_id: uuid.UUID, user: CurrentUser, session: DbSession
) -> Envelope[AttemptOut]:
    """Результат попытки для owner/учителя/admin (ответы — после finish)."""
    result = await attempts_svc.get_attempt_result(session, user, attempt_id)
    return Envelope(data=await _attempt_out(session, result))
