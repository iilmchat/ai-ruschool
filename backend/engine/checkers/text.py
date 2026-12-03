"""Чекер текстового ответа: lower_trim / lower_trim_strip_punct (ADR-013).

Правила:

* ``normalize`` — ``None``/``lower_trim``/``lower_trim_strip_punct``
  (None = ``lower_trim`` по умолчанию);
* Unicode NFC, схлопывание пробелов, trim, lower; для ``subject: russian``
  ё ≡ е (и в ответе, и в ``accepted``);
* ``lower_trim_strip_punct`` удаляет ``.,!?;:—–«»"()``, но сохраняет дефис
  и мягкий знак; пунктуационные задания используют ``lower_trim``;
* ответ > 300 символов, пустой/нестроковый → incorrect;
* ``accepted``: 1–20 непустых вариантов, иначе ``InvalidExerciseError``.
"""

from domains.content.models import Exercise
from domains.content.text_norm import (
    SUPPORTED_NORMALIZERS,
    normalize_text,
)
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

MAX_ANSWER_LENGTH = 300
MAX_ACCEPTED = 20


def _validate_accepted(accepted: list[str] | None) -> list[str]:
    """Проверить конфигурацию accepted и вернуть его."""
    if not accepted or len(accepted) > MAX_ACCEPTED:
        raise InvalidExerciseError(
            f"text: accepted должен содержать 1–{MAX_ACCEPTED} вариантов"
        )
    for item in accepted:
        if not isinstance(item, str) or not item.strip():
            raise InvalidExerciseError("text: accepted содержит пустой вариант")
    return accepted


def check_text(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить текстовый ответ с нормализованными вариантами accepted."""
    normalize = exercise.check.normalize
    if normalize not in SUPPORTED_NORMALIZERS:
        raise InvalidExerciseError(f"text: неподдерживаемая нормализация {normalize!r}")
    accepted = _validate_accepted(exercise.check.accepted)

    raw = answer.value
    if not isinstance(raw, str):
        return Outcome(ratio=0.0, correct_answer=list(accepted))
    if len(raw) > MAX_ANSWER_LENGTH:
        return Outcome(ratio=0.0, correct_answer=list(accepted))
    normalized_answer = normalize_text(raw, subject, normalize)
    if not normalized_answer:
        return Outcome(ratio=0.0, correct_answer=list(accepted))
    expected = {
        normalize_text(item, subject, normalize) for item in accepted
    }
    ratio = 1.0 if normalized_answer in expected else 0.0
    return Outcome(ratio=ratio, correct_answer=list(accepted))
