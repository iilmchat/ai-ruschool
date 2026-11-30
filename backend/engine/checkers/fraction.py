"""Чекер дробей: Fraction, эквивалентность и требование несократимости."""

import math
import re

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

_FRACTION_RE = re.compile(r"^([+-]?\d+)\s*/\s*([+-]?\d+)$")
_MAX_INPUT_LEN = 64


def _parse_answer(answer: Answer) -> tuple[int, int] | None:
    """Вернуть (числитель, знаменатель) ответа; None для невалидного ввода."""
    if answer.numerator is not None and answer.denominator is not None:
        return (answer.numerator, answer.denominator)
    raw = answer.value
    if isinstance(raw, bool) or raw is None:
        return None
    if isinstance(raw, int):
        return (raw, 1)
    if not isinstance(raw, str) or len(raw) > _MAX_INPUT_LEN:
        return None
    match = _FRACTION_RE.fullmatch(raw.strip())
    if match is None:
        return None
    return (int(match.group(1)), int(match.group(2)))


def _is_simplified(numerator: int, denominator: int) -> bool:
    """Проверить, что дробь несократима (знак не важен)."""
    return math.gcd(abs(numerator), abs(denominator)) == 1


def check_fraction(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить дробь ученика с эталоном по значению, не по записи."""
    expected_numerator = exercise.check.numerator
    expected_denominator = exercise.check.denominator
    if expected_numerator is None or expected_denominator is None or expected_denominator == 0:
        raise InvalidExerciseError("fraction: не заданы корректные numerator/denominator")

    expected_text = f"{expected_numerator}/{expected_denominator}"
    parsed = _parse_answer(answer)
    if parsed is None or parsed[1] == 0:
        return Outcome(ratio=0.0, correct_answer=expected_text)

    numerator, denominator = parsed
    equivalent = numerator * expected_denominator == expected_numerator * denominator
    if not equivalent:
        return Outcome(ratio=0.0, correct_answer=expected_text)
    if exercise.check.requireSimplified is True and not _is_simplified(
        numerator, denominator
    ):
        return Outcome(ratio=0.0, correct_answer=expected_text)
    return Outcome(ratio=1.0, correct_answer=expected_text)
