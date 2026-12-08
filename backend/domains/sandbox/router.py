"""Роутер песочницы: POST /api/v1/sandbox/run (S-25, ADR-016)."""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from pydantic import Field
from redis.asyncio import Redis

from app.base import CamelModel
from app.config import settings
from app.deps import DbSession, require_role
from app.errors import internal_error
from app.ratelimit import enforce_rate_limit
from app.schemas import Envelope
from domains.auth.models import User
from domains.sandbox import service as sandbox_svc

router = APIRouter(prefix="/api/v1/sandbox", tags=["sandbox"])
StudentOnly = Annotated[User, Depends(require_role("student"))]


class SandboxRunIn(CamelModel):
    """Запрос исполнения кода в песочнице."""

    attempt_id: uuid.UUID | None = None
    assignment_id: uuid.UUID | None = None
    language: str = Field(min_length=1, max_length=32)
    code: str = Field(min_length=1, max_length=settings.sandbox_max_code_bytes)
    stdin: str | None = Field(
        default=None, max_length=settings.sandbox_max_code_bytes
    )


class SandboxRunOut(CamelModel):
    """Результат исполнения; аудит не содержит кода/вывода."""

    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
    truncated: bool


def get_sandbox_client() -> sandbox_svc.SandboxClient:
    """Собрать клиент runner из настроек."""
    return sandbox_svc.SandboxClient(
        settings.sandbox_url, settings.sandbox_timeout_s
    )


SandboxDep = Annotated[sandbox_svc.SandboxClient, Depends(get_sandbox_client)]


def _redis(request: Request) -> Redis:
    client: Redis | None = getattr(request.app.state, "redis", None)
    if client is None:
        raise internal_error("Redis недоступен")
    return client


@router.post("/run", response_model=Envelope[SandboxRunOut])
async def run(
    payload: SandboxRunIn,
    request: Request,
    student: StudentOnly,
    session: DbSession,
    client: SandboxDep,
) -> Envelope[SandboxRunOut]:
    """Выполнить Python-код ученика, владеющего attempt/assignment."""
    await enforce_rate_limit(
        _redis(request),
        f"sandbox:student:{student.id}",
        settings.ratelimit_sandbox_student_limit,
        settings.ratelimit_sandbox_student_window_s,
    )
    result = await sandbox_svc.run_code(
        session,
        student,
        client,
        attempt_id=payload.attempt_id,
        assignment_id=payload.assignment_id,
        language=payload.language,
        code=payload.code,
        stdin=payload.stdin,
    )
    return Envelope(
        data=SandboxRunOut(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.exit_code,
            duration_ms=result.duration_ms,
            truncated=result.truncated,
        )
    )
