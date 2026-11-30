"""Чекер порядка: частичный балл за верные позиции (ADR-003)."""

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer


def check_ordering(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Сравнить порядок ученика с эталоном по позициям."""
    correct_order = exercise.check.correctOrder
    if not correct_order:
        raise InvalidExerciseError("order: не задан correctOrder")
    actual = answer.order or []
    matched = sum(
        1
        for position, expected in enumerate(correct_order)
        if position < len(actual) and actual[position].strip() == expected.strip()
    )
    return Outcome(
        ratio=matched / len(correct_order),
        correct_answer=list(correct_order),
    )
