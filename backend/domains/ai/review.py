"""AI-учитель: анализ решения и флаги античита (S-21a, ADR-011).

Изображение во внешний провайдер не отправляется: только текст задания,
метаданные файла и история попыток. Ответ модели — строгий JSON; берём только
analysis/flags/confidence, неизвестные флаги отбрасываем. Вердикт не меняется.
"""

import json
import logging
import re
import uuid
from dataclasses import dataclass
from datetime import timedelta
from typing import Any

from pydantic import ValidationError
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.errors import ai_unavailable, submission_not_ready
from domains.attempts.models import Answer as AnswerRow
from domains.attempts.models import Attempt
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.content.models import Exercise
from domains.content.service import find_exercise, load_lesson_row
from domains.llm.gateway import LLMGateway
from domains.llm.models import (
    LLMMessage,
    LLMRequest,
    NoProviderAvailable,
    ProviderTimeout,
    QuotaExceeded,
)
from domains.llm.pii import file_extension, mask_meta, mask_text
from domains.submissions import service as submissions_svc
from domains.submissions.models import Submission

logger = logging.getLogger(__name__)

SYSTEM_REVIEW = (
    "Ты — ассистент учителя. Проанализируй, как ученик мог решать задание. "
    "НЕ выноси вердикт и НЕ оценивай правильность. Верни строго JSON: "
    '{"analysis": "...", "flags": ["..."], "confidence": 0.0}. '
    "analysis — до 500 символов, без HTML; confidence — от 0 до 1. "
    "Допустимые флаги: low_effort, plagiarism_suspected, "
    "ai_assistance_suspected, profile_mismatch."
)
FLAG_WHITELIST = frozenset(
    {
        "low_effort",
        "plagiarism_suspected",
        "ai_assistance_suspected",
        "profile_mismatch",
    }
)
MAX_ANALYSIS = 500
_TAG_RE = re.compile(r"<[^>]+>")
_SCRIPT_RE = re.compile(r"(?is)<(script|style)[^>]*>.*?</\1>")
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


@dataclass(frozen=True)
class ReviewFlag:
    """Флаг античита (только сигнал)."""

    code: str
    confidence: float | None = None


@dataclass(frozen=True)
class ReviewAssistResult:
    """Ответ AI-учителя."""

    analysis: str
    flags: list[ReviewFlag]
    confidence: float
    provider: str | None


def _sanitize_analysis(raw: Any) -> str:
    if not isinstance(raw, str):
        return ""
    text = _SCRIPT_RE.sub(" ", raw)
    text = _TAG_RE.sub(" ", text)
    text = _CONTROL_RE.sub("", text)
    text = " ".join(text.split()).strip()
    return mask_text(text)[:MAX_ANALYSIS]


def _confidence(raw: Any) -> float:
    if isinstance(raw, bool) or not isinstance(raw, (int, float)):
        return 0.0
    return max(0.0, min(1.0, float(raw)))


def _parse_json(text: str) -> dict[str, Any]:
    """Достать JSON из ответа модели (в т.ч. из ```json-блока)."""
    candidate = text.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start < 0 or end <= start:
        return {}
    try:
        parsed = json.loads(candidate[start : end + 1])
    except (json.JSONDecodeError, TypeError):
        return {}
    return parsed if isinstance(parsed, dict) else {}


def _provider_flags(raw: Any) -> dict[str, float | None]:
    result: dict[str, float | None] = {}
    if not isinstance(raw, list):
        return result
    for item in raw:
        if isinstance(item, str):
            code = item.strip()
            confidence: float | None = None
        elif isinstance(item, dict):
            code = str(item.get("code") or item.get("name") or "").strip()
            confidence = (
                _confidence(item.get("confidence"))
                if item.get("confidence") is not None
                else None
            )
        else:
            continue
        if code in FLAG_WHITELIST:
            result[code] = confidence
    return result


async def _history(
    session: AsyncSession, submission: Submission, attempt: Attempt | None
) -> tuple[int, str, list[str]]:
    """Вернуть (число ответов, текст истории, verdicts) без payload/ПДн."""
    if attempt is None:
        return 0, "Попытка отсутствует.", []
    rows = (
        await session.execute(
            select(Attempt)
            .where(
                Attempt.student_id == submission.student_id,
                Attempt.lesson_id == attempt.lesson_id,
            )
            .order_by(Attempt.started_at.desc())
            .limit(settings.ai_review_history_limit)
        )
    ).scalars()
    attempts = list(rows)
    attempt_ids = [item.id for item in attempts]
    answers: list[AnswerRow] = []
    if attempt_ids:
        answers = list(
            (
                await session.execute(
                    select(AnswerRow).where(
                        AnswerRow.attempt_id.in_(attempt_ids)
                    )
                )
            ).scalars()
        )
    verdicts = [answer.verdict for answer in answers]
    lines = [
        (
            f"Попытка {item.started_at.isoformat()}: статус {item.status}, "
            f"балл {item.score}."
        )
        for item in attempts
    ]
    hints = sum(answer.hints_used for answer in answers)
    lines.append(
        f"Ответов: {len(answers)}, подсказок использовано: {hints}."
    )
    return len(answers), "\n".join(lines), verdicts


async def _plagiarism_suspected(
    session: AsyncSession, submission: Submission, attempt: Attempt | None
) -> bool:
    """Совпадение метаданных с другой работой того же задания (без содержимого)."""
    if attempt is None or submission.exercise_id is None:
        return False
    rows = (
        await session.execute(
            select(Submission.id)
            .join(Attempt, Attempt.id == Submission.attempt_id)
            .where(
                Attempt.lesson_id == attempt.lesson_id,
                Submission.exercise_id == submission.exercise_id,
                Submission.id != submission.id,
                or_(
                    Submission.size_bytes == submission.size_bytes,
                    Submission.original_name == submission.original_name,
                ),
            )
            .limit(1)
        )
    ).scalars()
    return rows.first() is not None


def _local_flags(
    submission: Submission,
    attempt: Attempt | None,
    answer_count: int,
    plagiarism: bool,
) -> dict[str, float | None]:
    flags: dict[str, float | None] = {}
    if (
        submission.size_bytes < settings.ai_review_low_effort_bytes
        or attempt is None
        or answer_count == 0
    ):
        flags["low_effort"] = None
    if plagiarism:
        flags["plagiarism_suspected"] = None
    if attempt is not None:
        delta = submission.created_at - attempt.started_at
        if delta <= timedelta(seconds=settings.ai_review_fast_submission_s):
            flags["profile_mismatch"] = None
    return flags


def _build_messages(
    *,
    submission: Submission,
    exercise_prompt: str,
    history: str,
) -> list[LLMMessage]:
    extension = file_extension(submission.original_name) or "unknown"
    task_text = mask_text(exercise_prompt) or "(задание не привязано)"
    context = (
        f"Задание: {task_text}\n"
        f"Файл: mime={submission.mime}, size={submission.size_bytes}, "
        f"ext={extension}.\n"
        f"История ученика:\n{mask_text(history)}"
    )
    return [
        LLMMessage(role="system", content=SYSTEM_REVIEW),
        LLMMessage(role="user", content=context),
    ]


async def review_assist(
    session: AsyncSession,
    teacher: User,
    gateway: LLMGateway,
    *,
    submission_id: uuid.UUID,
    force: bool,
) -> ReviewAssistResult:
    """Проанализировать работу и вернуть сигналы без изменения вердикта."""
    submission = await submissions_svc.load_submission(session, submission_id)
    await submissions_svc.ensure_can_review(session, teacher, submission)
    if submission.status != "uploaded" and not force:
        raise submission_not_ready(
            "Работа уже проверена; для повторного AI-анализа нужен force"
        )

    attempt: Attempt | None = None
    exercise_prompt = ""
    if submission.attempt_id is not None:
        attempt = await session.get(Attempt, submission.attempt_id)
        if attempt is not None and submission.exercise_id:
            lesson = await load_lesson_row(session, str(attempt.lesson_id))
            raw = find_exercise(lesson["content_json"], submission.exercise_id)
            if raw is not None:
                try:
                    exercise = Exercise.model_validate(raw)
                    exercise_prompt = exercise.prompt
                except ValidationError:
                    exercise_prompt = ""

    answer_count, history, _verdicts = await _history(session, submission, attempt)
    plagiarism = await _plagiarism_suspected(session, submission, attempt)
    local_flags = _local_flags(
        submission, attempt, answer_count, plagiarism
    )

    try:
        response = await gateway.complete(
            LLMRequest(
                messages=_build_messages(
                    submission=submission,
                    exercise_prompt=exercise_prompt,
                    history=history,
                ),
                task="review",
                max_tokens=600,
                temperature=0.2,
            )
        )
    except (NoProviderAvailable, QuotaExceeded, ProviderTimeout) as exc:
        raise ai_unavailable() from exc

    payload = _parse_json(response.text)
    analysis = _sanitize_analysis(payload.get("analysis"))
    confidence = _confidence(payload.get("confidence"))
    provider_flags = _provider_flags(payload.get("flags"))
    merged: dict[str, float | None] = dict(local_flags)
    for code, flag_confidence in provider_flags.items():
        # ai_assistance_suspected — только если явно вернул провайдер.
        merged[code] = flag_confidence
    flags = [
        ReviewFlag(code=code, confidence=value)
        for code, value in sorted(merged.items())
    ]
    tokens = response.tokens_in + response.tokens_out
    await audit_svc.record(
        session,
        teacher,
        "ai.review.assisted",
        target=f"submission:{submission.id}",
        meta=mask_meta(
            {
                "submissionId": str(submission.id),
                "teacherId": str(teacher.id),
                "provider": response.provider,
                "flags": [item.code for item in flags],
                "tokens": tokens,
            }
        ),
    )
    logger.info(
        "ai.review.assisted submission=%s flags=%s",
        submission.id,
        ",".join(item.code for item in flags),
    )
    return ReviewAssistResult(
        analysis=analysis,
        flags=flags,
        confidence=confidence,
        provider=response.provider,
    )
