"""Бизнес-логика загрузок решений и ревью (SPEC § 2, ADR-006, S-06).

Файл кладётся в приватный S3 по ключу из UUID; в БД — только метаданные.
Ревью `accepted` засчитывает баллы задания `manual_review`, `rejected` — 0;
если попытка уже завершена, мастерство пересчитывается без инкремента попыток.
"""

import uuid
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import (
    file_too_large,
    forbidden,
    invalid_file_type,
    not_found,
    storage_error,
    submission_limit_reached,
    submission_not_found,
    unprocessable,
)
from app.storage import Storage, StorageError
from db.session import SessionLocal, db_context
from domains.attempts import service as attempts_svc
from domains.attempts.models import Answer as AnswerRow
from domains.attempts.models import Attempt
from domains.auth.models import User
from domains.classes import service as classes_svc
from domains.consent.service import ensure_processing_allowed
from domains.content.models import Exercise
from domains.content.service import find_exercise, load_lesson_row
from domains.progress import service as progress_svc
from domains.submissions.models import Submission

SUBMISSION_STATUSES = ("uploaded", "reviewed", "rejected")

#: Разрешённые MIME → каноническое расширение для ключа S3.
_EXT_BY_MIME: dict[str, str] = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "application/pdf": ".pdf",
}
_SUFFIXES_BY_MIME: dict[str, frozenset[str]] = {
    "image/jpeg": frozenset({".jpg", ".jpeg"}),
    "image/png": frozenset({".png"}),
    "image/webp": frozenset({".webp"}),
    "application/pdf": frozenset({".pdf"}),
}


def _now() -> datetime:
    return datetime.now(UTC)


def allowed_mime() -> set[str]:
    """Whitelist MIME из env (``UPLOAD_ALLOWED_MIME``)."""
    return {
        item.strip().lower()
        for item in settings.upload_allowed_mime.split(",")
        if item.strip()
    }


def sniff_mime(data: bytes) -> str | None:
    """Определить MIME по сигнатуре файла (без доверия имени/заголовку)."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(b"%PDF-"):
        return "application/pdf"
    return None


def validate_file(data: bytes, declared_mime: str, filename: str) -> str:
    """Проверить размер, MIME, расширение и сигнатуру; вернуть MIME."""
    if not data:
        raise invalid_file_type("Пустой файл не принимается")
    max_bytes = settings.upload_max_size_mb * 1024 * 1024
    if len(data) > max_bytes:
        raise file_too_large(
            f"Файл больше {settings.upload_max_size_mb} МБ"
        )
    mime = declared_mime.split(";", 1)[0].strip().lower()
    if mime not in allowed_mime() or mime not in _EXT_BY_MIME:
        raise invalid_file_type(
            "Допустимы JPEG, PNG, WebP или PDF"
        )
    suffix = Path(filename).suffix.lower()
    if suffix not in _SUFFIXES_BY_MIME[mime]:
        raise invalid_file_type("Расширение файла не соответствует типу")
    detected = sniff_mime(data)
    if detected != mime:
        raise invalid_file_type("Содержимое файла не соответствует типу")
    return mime


def safe_original_name(filename: str | None) -> str:
    """Оставить только имя без пути; обрезать до 255 символов."""
    name = Path(filename or "file").name.replace("\x00", "").strip()
    return name[:255] or "file"


def build_file_key(
    student_id: uuid.UUID, attempt_id: uuid.UUID | None, mime: str
) -> str:
    """Ключ S3: submissions/{student}/{attempt|standalone}/{uuid}.{ext}."""
    scope = str(attempt_id) if attempt_id is not None else "standalone"
    return f"submissions/{student_id}/{scope}/{uuid.uuid4().hex}{_EXT_BY_MIME[mime]}"


async def _count_uploads(
    session: AsyncSession,
    student_id: uuid.UUID,
    attempt_id: uuid.UUID | None,
    exercise_id: str | None,
) -> int:
    conditions = [Submission.student_id == student_id]
    if attempt_id is None:
        conditions.append(Submission.attempt_id.is_(None))
    else:
        conditions.append(Submission.attempt_id == attempt_id)
    if exercise_id is None:
        conditions.append(Submission.exercise_id.is_(None))
    else:
        conditions.append(Submission.exercise_id == exercise_id)
    return int(
        await session.scalar(
            select(func.count()).select_from(Submission).where(*conditions)
        )
        or 0
    )


async def create_submission(
    session: AsyncSession,
    student: User,
    *,
    attempt_id: uuid.UUID | None,
    exercise_id: str | None,
    original_name: str,
    mime: str,
    data: bytes,
) -> Submission:
    """Проверить права/лимиты и сохранить метаданные загрузки."""
    await ensure_processing_allowed(session, student)
    if attempt_id is not None:
        attempt = await attempts_svc.get_attempt_for_student(
            session, student, attempt_id
        )
        if not exercise_id:
            raise unprocessable("Для загрузки по попытке нужен exerciseId")
        lesson = await load_lesson_row(session, str(attempt.lesson_id))
        raw = find_exercise(lesson["content_json"], exercise_id)
        if raw is None:
            raise not_found("Задание не найдено в уроке")
        try:
            exercise = Exercise.model_validate(raw)
        except ValidationError as exc:
            raise unprocessable("Некорректная конфигурация задания") from exc
        if exercise.type != "manual_review":
            raise unprocessable(
                "Загрузка решения доступна только для manual_review"
            )

    count = await _count_uploads(session, student.id, attempt_id, exercise_id)
    if count >= settings.max_submissions_per_exercise:
        raise submission_limit_reached(
            f"Не более {settings.max_submissions_per_exercise} загрузок на задание"
        )

    submission = Submission(
        student_id=student.id,
        attempt_id=attempt_id,
        exercise_id=exercise_id,
        file_key=build_file_key(student.id, attempt_id, mime),
        original_name=original_name,
        mime=mime,
        size_bytes=len(data),
        status="uploaded",
    )
    session.add(submission)
    await session.flush()
    return submission


async def store_file(
    storage: Storage, submission: Submission, data: bytes
) -> None:
    """Загрузить байты в S3; ошибки хранилища → 500 storage_error."""
    try:
        await storage.put_object(submission.file_key, data, submission.mime)
    except StorageError as exc:
        raise storage_error(str(exc)) from exc


async def signed_url(storage: Storage, submission: Submission) -> str:
    """Подписанная ссылка на файл с TTL из настроек."""
    try:
        return await storage.presigned_get_url(
            submission.file_key, settings.signed_url_ttl_s
        )
    except StorageError as exc:
        raise storage_error(str(exc)) from exc


async def _exists_privileged(submission_id: uuid.UUID) -> bool:
    """Проверить существование загрузки без RLS (для 403 vs 404)."""
    async with db_context(None, "admin"):
        async with SessionLocal() as admin_session:
            found = await admin_session.scalar(
                select(Submission.id).where(Submission.id == submission_id)
            )
            return found is not None


async def load_submission(
    session: AsyncSession, submission_id: uuid.UUID
) -> Submission:
    """Найти загрузку; скрытую RLS чужую — 403, несуществующую — 404."""
    submission = await session.get(Submission, submission_id)
    if submission is None:
        if await _exists_privileged(submission_id):
            raise forbidden("Нет доступа к этой загрузке")
        raise submission_not_found("Загрузка не найдена")
    return submission


async def ensure_can_view(
    session: AsyncSession, user: User, submission: Submission
) -> None:
    """Owner, admin или учитель класса, где состоит ученик."""
    if user.role == "admin" or submission.student_id == user.id:
        return
    if user.role == "teacher" and await classes_svc.teacher_owns_student(
        session, user.id, submission.student_id
    ):
        return
    raise forbidden("Нет доступа к этой загрузке")


async def ensure_can_review(
    session: AsyncSession, teacher: User, submission: Submission
) -> None:
    """Ревью — только учитель класса ученика (admin проходит)."""
    if teacher.role == "admin":
        return
    if teacher.role == "teacher" and await classes_svc.teacher_owns_student(
        session, teacher.id, submission.student_id
    ):
        return
    raise forbidden("Ревью доступно учителю класса ученика")


async def list_queue(
    session: AsyncSession,
    *,
    status: str | None,
    limit: int,
    offset: int,
) -> tuple[list[tuple[Submission, str]], int]:
    """Очередь загрузок (RLS уже ограничивает учителя своими классами)."""
    conditions = []
    if status is not None:
        conditions.append(Submission.status == status)
    statement = (
        select(Submission, User.display_name)
        .join(User, User.id == Submission.student_id)
        .where(*conditions)
        .order_by(Submission.created_at.desc(), Submission.id)
        .limit(limit)
        .offset(offset)
    )
    rows = (await session.execute(statement)).all()
    total = int(
        await session.scalar(
            select(func.count()).select_from(Submission).where(*conditions)
        )
        or 0
    )
    return [(submission, name) for submission, name in rows], total


async def _apply_review_to_attempt(
    session: AsyncSession, submission: Submission, *, accepted: bool
) -> None:
    """Обновить ответ manual_review, балл попытки и прогресс."""
    if submission.attempt_id is None or submission.exercise_id is None:
        return
    attempt = await session.get(Attempt, submission.attempt_id)
    if attempt is None:
        return
    lesson = await load_lesson_row(session, str(attempt.lesson_id))
    content: dict[str, Any] = lesson["content_json"]
    raw = find_exercise(content, submission.exercise_id)
    if raw is None:
        return
    try:
        exercise = Exercise.model_validate(raw)
    except ValidationError:
        return
    points = exercise.points
    now = _now()
    answer = await session.get(
        AnswerRow, (attempt.id, submission.exercise_id)
    )
    if answer is None:
        answer = AnswerRow(
            attempt_id=attempt.id,
            exercise_id=submission.exercise_id,
            payload={},
            verdict="correct" if accepted else "incorrect",
            score=Decimal(str(points if accepted else 0)),
            hints_used=0,
            created_at=now,
            updated_at=now,
        )
        session.add(answer)
    else:
        answer.verdict = "correct" if accepted else "incorrect"
        answer.score = Decimal(str(points if accepted else 0))
        answer.updated_at = now
    await session.flush()

    answers = list(
        (
            await session.execute(
                select(AnswerRow).where(AnswerRow.attempt_id == attempt.id)
            )
        ).scalars()
    )
    total = round(sum(float(item.score) for item in answers), 2)
    max_total = 0
    for item in answers:
        raw_answer = find_exercise(content, item.exercise_id)
        if raw_answer is not None:
            max_total += int(raw_answer.get("points", 1))
    attempt.score = Decimal(str(total))
    await session.flush()
    if attempt.status == "finished":
        ratio = total / max_total if max_total else 0.0
        await progress_svc.recalculate_mastery(
            session, attempt.student_id, attempt.lesson_id, ratio
        )


async def review(
    session: AsyncSession,
    teacher: User,
    submission_id: uuid.UUID,
    *,
    verdict: str,
    comment: str | None,
) -> Submission:
    """Принять/отклонить решение; принятие засчитывает баллы manual_review."""
    if verdict not in {"accepted", "rejected"}:
        raise unprocessable("verdict: accepted | rejected")
    submission = await load_submission(session, submission_id)
    await ensure_can_review(session, teacher, submission)
    submission.verdict = verdict
    submission.status = "reviewed" if verdict == "accepted" else "rejected"
    submission.teacher_comment = (comment or "").strip()[:2000] or None
    submission.reviewed_at = _now()
    submission.reviewed_by = teacher.id
    await _apply_review_to_attempt(
        session, submission, accepted=verdict == "accepted"
    )
    await session.flush()
    return submission


async def enqueue_scan(arq: Any, submission_id: uuid.UUID) -> str | None:
    """Поставить фоновую проверку файла; job id идемпотентен по submission."""
    if arq is None:
        return None
    job_id = f"scan:{submission_id}"
    try:
        job = await arq.enqueue_job(
            "scan_submission", str(submission_id), _job_id=job_id
        )
    except Exception:
        return None
    return job.job_id if job is not None else job_id
