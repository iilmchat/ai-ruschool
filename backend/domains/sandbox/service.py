"""Сервис песочницы: BOLA, вызов runner и аудит (S-25, ADR-016)."""

import logging
import uuid
from dataclasses import dataclass
from typing import Any

import httpx
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import sandbox_unavailable, unprocessable
from domains.assignments import service as assignments_svc
from domains.attempts import service as attempts_svc
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.consent.service import ensure_processing_allowed

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SandboxResult:
    """Результат runner (уже с обрезанным выводом)."""

    stdout: str
    stderr: str
    exit_code: int
    duration_ms: int
    truncated: bool


async def _post_run(
    *,
    url: str,
    timeout_s: float,
    code: str,
    stdin: str | None,
    run_timeout_s: float | None = None,
) -> httpx.Response:
    """Один HTTP-вызов runner (вынесен для fake в тестах)."""
    payload: dict[str, object] = {
        "language": "python",
        "code": code,
        "stdin": stdin,
    }
    if run_timeout_s is not None:
        payload["timeoutS"] = run_timeout_s
    async with httpx.AsyncClient(timeout=timeout_s) as client:
        return await client.post(f"{url.rstrip('/')}/run", json=payload)


class SandboxClient:
    """Клиент runner-а; ошибки транспорта → 503 sandbox_unavailable."""

    def __init__(self, base_url: str, timeout_s: float) -> None:
        self.base_url = base_url
        self.timeout_s = timeout_s

    async def run(
        self,
        *,
        code: str,
        stdin: str | None,
        timeout_s: float | None = None,
    ) -> SandboxResult:
        """Выполнить код и провалидировать ответ runner."""
        try:
            response = await _post_run(
                url=self.base_url,
                timeout_s=self.timeout_s,
                code=code,
                stdin=stdin,
                run_timeout_s=timeout_s,
            )
        except (httpx.TimeoutException, httpx.RequestError) as exc:
            logger.warning("sandbox runner unavailable: %s", type(exc).__name__)
            raise sandbox_unavailable() from exc

        if response.status_code == 422:
            raise unprocessable("Песочница отклонила запрос")
        if response.status_code != 200:
            raise sandbox_unavailable()

        try:
            payload: Any = response.json()
        except ValueError as exc:
            raise sandbox_unavailable() from exc
        if not isinstance(payload, dict):
            raise sandbox_unavailable()
        stdout = payload.get("stdout")
        stderr = payload.get("stderr")
        exit_code = payload.get("exitCode")
        duration_ms = payload.get("durationMs")
        truncated = payload.get("truncated")
        if (
            not isinstance(stdout, str)
            or not isinstance(stderr, str)
            or isinstance(exit_code, bool)
            or not isinstance(exit_code, int)
            or isinstance(duration_ms, bool)
            or not isinstance(duration_ms, int)
            or not isinstance(truncated, bool)
        ):
            raise sandbox_unavailable()
        return SandboxResult(
            stdout=stdout,
            stderr=stderr,
            exit_code=exit_code,
            duration_ms=duration_ms,
            truncated=truncated,
        )


async def run_code(
    session: AsyncSession,
    student: User,
    client: SandboxClient,
    *,
    attempt_id: uuid.UUID | None,
    assignment_id: uuid.UUID | None,
    language: str,
    code: str,
    stdin: str | None,
) -> SandboxResult:
    """Проверить доступ/лимиты, вызвать runner и записать аудит."""
    if language != "python":
        raise unprocessable("Поддерживается только язык python")
    if len(code.encode("utf-8")) > settings.sandbox_max_code_bytes:
        raise unprocessable("Код больше 20 КБ")
    if attempt_id is None and assignment_id is None:
        raise unprocessable("Укажите attemptId или assignmentId")

    if attempt_id is not None:
        await attempts_svc.get_attempt_for_student(session, student, attempt_id)
    if assignment_id is not None:
        assignment = await assignments_svc.get_assignment(
            session, assignment_id
        )
        await assignments_svc.ensure_student_member(
            session, student.id, assignment.class_id
        )
    await ensure_processing_allowed(session, student)

    result = await client.run(code=code, stdin=stdin)
    meta: dict[str, Any] = {
        "language": language,
        "exitCode": result.exit_code,
        "durationMs": result.duration_ms,
        "truncated": result.truncated,
    }
    target: str
    if attempt_id is not None:
        meta["attemptId"] = str(attempt_id)
        target = f"attempt:{attempt_id}"
    else:
        meta["assignmentId"] = str(assignment_id)
        target = f"assignment:{assignment_id}"
    await audit_svc.record(
        session, student, "sandbox.run", target=target, meta=meta
    )
    return result
