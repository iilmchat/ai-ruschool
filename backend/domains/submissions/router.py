"""Роутер /api/v1/submissions (SPEC § 2, ADR-006, S-06).

Загрузка — только ученик (multipart, whitelist MIME/размер, consent, лимит);
очередь и ревью — учитель класса (admin проходит); ссылки на файлы — подписанные
с TTL. Метаданные и права проверяются в сервисе, RLS дублирует изоляцию в БД.
"""

import uuid
from datetime import datetime
from typing import Annotated, Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    Query,
    Request,
    UploadFile,
    status,
)
from pydantic import Field
from sqlalchemy.ext.asyncio import AsyncSession

from app.base import CamelModel
from app.config import settings
from app.deps import CurrentUser, DbSession, require_role
from app.errors import file_too_large, internal_error
from app.ratelimit import enforce_rate_limit
from app.schemas import Envelope
from app.storage import Storage, get_storage
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.submissions import service as submissions_svc
from domains.submissions.models import Submission

router = APIRouter(prefix="/api/v1/submissions", tags=["submissions"])

TeacherOnly = Annotated[User, Depends(require_role("teacher"))]
StudentOnly = Annotated[User, Depends(require_role("student"))]
StorageDep = Annotated[Storage, Depends(get_storage)]
QueueStatus = Literal["uploaded", "reviewed", "rejected"]


class SubmissionOut(CamelModel):
    """Метаданные загрузки и подписанная ссылка на файл."""

    id: str
    student_id: str
    student_name: str
    attempt_id: str | None
    exercise_id: str | None
    original_name: str
    mime: str
    size_bytes: int
    status: str
    verdict: str | None
    teacher_comment: str | None
    created_at: datetime
    reviewed_at: datetime | None
    reviewed_by: str | None
    signed_url: str
    expires_in: int


class SubmissionListOut(CamelModel):
    """Очередь загрузок с пагинацией."""

    items: list[SubmissionOut]
    total: int
    limit: int
    offset: int


class ReviewIn(CamelModel):
    """Ревью учителя: accepted/rejected и комментарий."""

    verdict: Literal["accepted", "rejected"]
    comment: str | None = Field(default=None, max_length=2000)


async def _student_name(session: AsyncSession, student_id: uuid.UUID) -> str:
    student = await session.get(User, student_id)
    return student.display_name if student is not None else ""


async def _out(
    session: AsyncSession, storage: Storage, submission: Submission
) -> SubmissionOut:
    name = await _student_name(session, submission.student_id)
    url = await submissions_svc.signed_url(storage, submission)
    return SubmissionOut(
        id=str(submission.id),
        student_id=str(submission.student_id),
        student_name=name,
        attempt_id=(
            str(submission.attempt_id)
            if submission.attempt_id is not None
            else None
        ),
        exercise_id=submission.exercise_id,
        original_name=submission.original_name,
        mime=submission.mime,
        size_bytes=submission.size_bytes,
        status=submission.status,
        verdict=submission.verdict,
        teacher_comment=submission.teacher_comment,
        created_at=submission.created_at,
        reviewed_at=submission.reviewed_at,
        reviewed_by=(
            str(submission.reviewed_by)
            if submission.reviewed_by is not None
            else None
        ),
        signed_url=url,
        expires_in=settings.signed_url_ttl_s,
    )


@router.post(
    "", status_code=status.HTTP_201_CREATED, response_model=Envelope[SubmissionOut]
)
async def upload_submission(
    request: Request,
    student: StudentOnly,
    session: DbSession,
    storage: StorageDep,
    file: UploadFile = File(...),
    attempt_id: uuid.UUID | None = Form(default=None, alias="attemptId"),
    exercise_id: str | None = Form(default=None, alias="exerciseId"),
) -> Envelope[SubmissionOut]:
    """Загрузить фото/скан решения (JPEG/PNG/WebP/PDF ≤ 10 МБ)."""
    redis = getattr(request.app.state, "redis", None)
    if redis is None:
        raise internal_error("Redis недоступен")
    await enforce_rate_limit(
        redis,
        f"submission:{student.id}",
        limit=settings.ratelimit_submission_limit,
        window_s=settings.ratelimit_submission_window_s,
    )

    max_bytes = settings.upload_max_size_mb * 1024 * 1024
    if file.size is not None and file.size > max_bytes:
        raise file_too_large(f"Файл больше {settings.upload_max_size_mb} МБ")
    data = await file.read()
    original_name = submissions_svc.safe_original_name(file.filename)
    mime = submissions_svc.validate_file(
        data, file.content_type or "", original_name
    )
    submission = await submissions_svc.create_submission(
        session,
        student,
        attempt_id=attempt_id,
        exercise_id=exercise_id,
        original_name=original_name,
        mime=mime,
        data=data,
    )
    await submissions_svc.store_file(storage, submission, data)
    job_id = await submissions_svc.enqueue_scan(
        getattr(request.app.state, "arq", None), submission.id
    )
    await audit_svc.record(
        session,
        student,
        "submissions.upload",
        target=f"submission:{submission.id}",
        meta={
            "mime": mime,
            "size": len(data),
            "attemptId": str(attempt_id) if attempt_id else None,
            "jobId": job_id,
        },
    )
    return Envelope(data=await _out(session, storage, submission))


@router.get("", response_model=Envelope[SubmissionListOut])
async def list_submissions(
    teacher: TeacherOnly,
    session: DbSession,
    storage: StorageDep,
    status_filter: Annotated[QueueStatus | None, Query(alias="status")] = "uploaded",
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Envelope[SubmissionListOut]:
    """Очередь ревью: учитель — свои классы, admin — все (RLS + пагинация)."""
    rows, total = await submissions_svc.list_queue(
        session, status=status_filter, limit=limit, offset=offset
    )
    items = [
        await _out(session, storage, submission) for submission, _name in rows
    ]
    return Envelope(
        data=SubmissionListOut(
            items=items, total=total, limit=limit, offset=offset
        )
    )


@router.get("/{submission_id}", response_model=Envelope[SubmissionOut])
async def get_submission(
    submission_id: uuid.UUID,
    user: CurrentUser,
    session: DbSession,
    storage: StorageDep,
) -> Envelope[SubmissionOut]:
    """Метаданные загрузки и подписанная ссылка (owner/teacher/admin)."""
    submission = await submissions_svc.load_submission(session, submission_id)
    await submissions_svc.ensure_can_view(session, user, submission)
    return Envelope(data=await _out(session, storage, submission))


@router.post("/{submission_id}/review", response_model=Envelope[SubmissionOut])
async def review_submission(
    submission_id: uuid.UUID,
    payload: ReviewIn,
    teacher: TeacherOnly,
    session: DbSession,
    storage: StorageDep,
) -> Envelope[SubmissionOut]:
    """Принять/отклонить решение; accepted засчитывает баллы manual_review."""
    submission = await submissions_svc.review(
        session,
        teacher,
        submission_id,
        verdict=payload.verdict,
        comment=payload.comment,
    )
    await audit_svc.record(
        session,
        teacher,
        "submissions.review",
        target=f"submission:{submission.id}",
        meta={
            "verdict": payload.verdict,
            "status": submission.status,
            "attemptId": (
                str(submission.attempt_id)
                if submission.attempt_id is not None
                else None
            ),
        },
    )
    return Envelope(data=await _out(session, storage, submission))
