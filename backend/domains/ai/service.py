"""Сервис сократической подсказки с guardrails (S-20b, ADR-011).

Модель не должна раскрывать эталон/полное решение: после ответа проверяем
correctAnswer и solutionSteps (engine) и при утечке возвращаем безопасный
шаблон. Текст вопроса/подсказки не пишется в логи и аудит.
"""

import logging
import re
import uuid
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from app.errors import ai_unavailable, conflict, not_found, unprocessable
from domains.attempts import service as attempts_svc
from domains.attempts.models import Answer as AnswerRow
from domains.audit import service as audit_svc
from domains.auth.models import User
from domains.consent.service import ensure_processing_allowed
from domains.content.models import Exercise
from domains.content.service import find_exercise, load_lesson_row
from domains.content.text_norm import normalize_text
from domains.llm.gateway import LLMGateway
from domains.llm.models import (
    LLMMessage,
    LLMRequest,
    NoProviderAvailable,
    QuotaExceeded,
)
from domains.llm.pii import mask_meta, mask_text
from engine import Answer as EngineAnswer
from engine import check
from engine.errors import EngineError

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "Ты — наставник. НЕ давай готовый ответ, НЕ приводи полное решение, "
    "НЕ пересказывай урок. Задай наводящий вопрос или подскажи следующий шаг. "
    "Не более 2 предложений и 300 символов. Язык — русский."
)
SAFE_HINT = (
    "С чего начать? Посмотри на условие и вспомни правило — "
    "попробуй следующий шаг сам."
)
MAX_HINT_LENGTH = 300
_MAX_HINTS = 3
_NUMBER_RE = re.compile(r"[+-]?\d+(?:[.,]\d+)?")


@dataclass(frozen=True)
class HintResult:
    """Результат подсказки для API."""

    hint: str
    hints_used: int
    provider: str | None
    blocked: bool


def _subject(content: dict[str, object]) -> str:
    raw = content.get("subject")
    return raw if isinstance(raw, str) else "math"


def _norm(text: str, subject: str) -> str:
    return normalize_text(text, subject, "lower_trim_strip_punct")


def _compact(text: str, subject: str) -> str:
    return re.sub(r"\s+", "", _norm(text, subject))


def _reference_values(
    exercise: Exercise, correct_answer: object
) -> list[str]:
    """Эталонные строки с учётом типа задания (option text вместо индекса)."""
    values: list[str] = []
    options = exercise.options or []
    if exercise.type == "single_choice" and isinstance(correct_answer, int):
        if 0 <= correct_answer < len(options):
            values.append(options[correct_answer])
    elif exercise.type == "multi_choice" and isinstance(correct_answer, list):
        for index in correct_answer:
            if isinstance(index, int) and 0 <= index < len(options):
                values.append(options[index])
    elif exercise.type == "ordering":
        if isinstance(correct_answer, list):
            values.append(" ".join(str(item) for item in correct_answer))
            values.extend(
                str(item) for item in correct_answer if len(str(item)) >= 3
            )
    elif exercise.type == "matching":
        if isinstance(correct_answer, list):
            for pair in correct_answer:
                if isinstance(pair, list) and len(pair) == 2:
                    values.append(str(pair[1]))
    elif isinstance(correct_answer, str):
        values.append(correct_answer)
    elif isinstance(correct_answer, list):
        values.extend(str(item) for item in correct_answer)
    return [value for value in values if value.strip()]


def _numeric_leak(hint: str, correct_answer: object) -> bool:
    """Сравнить числа из подсказки с числовым эталоном."""
    if isinstance(correct_answer, bool) or correct_answer is None:
        return False
    try:
        target = Decimal(str(correct_answer).replace(",", "."))
    except InvalidOperation:
        return False
    for raw in _NUMBER_RE.findall(hint):
        try:
            value = Decimal(raw.replace(",", "."))
        except InvalidOperation:
            continue
        if abs(value - target) <= Decimal("1e-9"):
            return True
    return False


def _leaks_answer(
    hint: str,
    exercise: Exercise,
    correct_answer: object,
    solution_steps: list[str],
    subject: str,
) -> bool:
    """True, если подсказка содержит эталон или шаг решения."""
    if exercise.type == "numeric_input" and _numeric_leak(hint, correct_answer):
        return True
    hint_norm = _norm(hint, subject)
    hint_compact = _compact(hint, subject)
    for value in _reference_values(exercise, correct_answer):
        normalized = _norm(value, subject)
        if not normalized:
            continue
        if len(normalized) <= 1:
            pattern = rf"(?<!\w){re.escape(normalized)}(?!\w)"
            if re.search(pattern, hint_norm):
                return True
        elif normalized in hint_norm:
            return True
    for step in solution_steps:
        compact = _compact(step, subject)
        if len(compact) >= 8 and compact in hint_compact:
            return True
    return False


def _safe_hint(hint: str) -> str:
    cleaned = " ".join(hint.split()).strip()
    if not cleaned:
        return SAFE_HINT
    return cleaned[:MAX_HINT_LENGTH]


def _mask_user_text(text: str, user: User) -> str:
    """Замаскировать ПДн текущего ученика, не трогая условие/математику."""
    return mask_text(
        text,
        names=(user.display_name,) if user.display_name else (),
        logins=(user.login,) if user.login else (),
        emails=(user.email,) if user.email else (),
    )


def _build_messages(
    *,
    subject: str,
    grade: object,
    prompt: str,
    hints_used: int,
    question: str | None,
    user: User,
) -> list[LLMMessage]:
    context = (
        f"Предмет: {subject}. Класс: {grade}. "
        f"Задание: {prompt} Использовано подсказок: {hints_used}."
    )
    if question:
        context += f" Вопрос ученика: {question}"
    return [
        LLMMessage(role="system", content=SYSTEM_PROMPT),
        LLMMessage(role="user", content=_mask_user_text(context, user)),
    ]


async def generate_hint(
    session: AsyncSession,
    student: User,
    gateway: LLMGateway,
    *,
    attempt_id: uuid.UUID,
    exercise_id: str,
    question: str | None,
) -> HintResult:
    """Проверить доступ, вызвать LLM и применить guardrails."""
    attempt = await attempts_svc.get_attempt_for_student(
        session, student, attempt_id
    )
    if attempt.status != "in_progress":
        raise conflict("Попытка уже завершена — подсказка недоступна")
    await ensure_processing_allowed(session, student)
    lesson = await load_lesson_row(
        session,
        str(attempt.lesson_id),
        allow_unpublished=False,
        not_published_code="lesson_not_published",
    )
    content: dict[str, object] = lesson["content_json"]
    raw_exercise = find_exercise(content, exercise_id)
    if raw_exercise is None:
        raise not_found("Задание не найдено в уроке")
    try:
        exercise = Exercise.model_validate(raw_exercise)
    except ValidationError as exc:
        raise unprocessable("Некорректная конфигурация задания") from exc

    subject = _subject(content)
    answer = await session.get(AnswerRow, (attempt.id, exercise_id))
    hints_used = answer.hints_used if answer is not None else 0
    request = LLMRequest(
        messages=_build_messages(
            subject=subject,
            grade=content.get("grade"),
            prompt=exercise.prompt,
            hints_used=hints_used,
            question=question,
            user=student,
        ),
        task="hint",
        max_tokens=200,
        temperature=0.6,
    )
    try:
        response = await gateway.complete(request)
    except (NoProviderAvailable, QuotaExceeded) as exc:
        raise ai_unavailable() from exc

    correct_answer: object = None
    solution_steps: list[str] = []
    try:
        verdict = check(
            exercise,
            EngineAnswer(),
            subject=subject,
            reveal_answer=True,
        )
        correct_answer = verdict.correctAnswer
    except EngineError:
        correct_answer = None
    raw_steps = raw_exercise.get("solutionSteps", [])
    if isinstance(raw_steps, list):
        solution_steps = [str(step) for step in raw_steps]

    blocked = _leaks_answer(
        response.text, exercise, correct_answer, solution_steps, subject
    )
    hint = SAFE_HINT if blocked else _safe_hint(response.text)
    if blocked:
        logger.info(
            "ai.hint.blocked attempt=%s exercise=%s", attempt.id, exercise_id
        )

    if answer is not None:
        answer.hints_used = min(_MAX_HINTS, answer.hints_used + 1)
        await session.flush()
        hints_used = answer.hints_used

    tokens = response.tokens_in + response.tokens_out
    await audit_svc.record(
        session,
        student,
        "ai.hint.issued",
        target=f"attempt:{attempt.id}",
        meta=mask_meta(
            {
                "attemptId": str(attempt.id),
                "exerciseId": exercise_id,
                "provider": response.provider,
                "blocked": blocked,
                "tokens": tokens,
                "hintsUsed": hints_used,
            }
        ),
    )
    return HintResult(
        hint=hint,
        hints_used=hints_used,
        provider=response.provider,
        blocked=blocked,
    )
