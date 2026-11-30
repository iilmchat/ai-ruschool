"""Чекер сопоставления пар: частичный балл за верные пары (ADR-003).

Пары сравниваются как множества с нормализацией пробелов вокруг элементов.
Повторяющиеся и лишние пары в ответе не дают дополнительных баллов.
"""

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer

Pair = tuple[str, str]


def _normalize_pair(raw: list[str]) -> Pair | None:
    """Привести пару к кортежу из двух обрезанных строк."""
    if len(raw) != 2:
        return None
    return (raw[0].strip(), raw[1].strip())


def check_matching(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить пары ученика с эталонными парами."""
    correct_pairs = exercise.check.correctPairs
    if not correct_pairs:
        raise InvalidExerciseError("matching: не задан correctPairs")

    expected = {
        (left.strip(), right.strip()) for left, right in correct_pairs
    }
    actual: set[Pair] = set()
    for raw in answer.pairs or []:
        pair = _normalize_pair(raw)
        if pair is not None:
            actual.add(pair)
    matched = len(expected & actual)
    return Outcome(
        ratio=matched / len(expected),
        correct_answer=[list(pair) for pair in sorted(expected)],
    )
