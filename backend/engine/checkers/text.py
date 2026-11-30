"""Чекер текстового ответа: lower_trim и политика ё/е (ADR-003).

Политика нормализации зафиксирована:

* ``normalize`` поддерживает ``lower_trim`` (по умолчанию): регистр
  приводится к нижнему, любые Unicode-пробелы схлопываются в один;
* для предмета ``russian`` дополнительно ``ё`` и ``е`` считаются
  эквивалентными — и в ответе, и в списке ``accepted``;
* пустой ответ всегда ``incorrect``.
"""

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

_SUPPORTED_NORMALIZERS = {None, "lower_trim"}


def _normalize_text(text: str, subject: str) -> str:
    """Схлопнуть пробелы, привести регистр и (для русского) ё к е."""
    normalized = " ".join(text.split()).lower()
    if subject == "russian":
        normalized = normalized.replace("ё", "е")
    return normalized


def check_text(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить текстовый ответ с любым из допустимых вариантов."""
    normalize = exercise.check.normalize
    if normalize not in _SUPPORTED_NORMALIZERS:
        raise InvalidExerciseError(f"text: неподдерживаемая нормализация {normalize!r}")
    accepted = exercise.check.accepted
    if not accepted:
        raise InvalidExerciseError("text: не задан accepted")

    raw = answer.value
    if not isinstance(raw, str):
        return Outcome(ratio=0.0, correct_answer=list(accepted))
    normalized_answer = _normalize_text(raw, subject)
    if not normalized_answer:
        return Outcome(ratio=0.0, correct_answer=list(accepted))
    expected = {_normalize_text(item, subject) for item in accepted}
    ratio = 1.0 if normalized_answer in expected else 0.0
    return Outcome(ratio=ratio, correct_answer=list(accepted))
