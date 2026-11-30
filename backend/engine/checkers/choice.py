"""Чекеры одиночного и множественного выбора (ADR-003).

Политика ``choice_set``: дубликаты индексов нормализуются (дедуплицируются),
порядок не важен. Частичный балл пропорционален числу верных выборов за
вычетом ошибочных: ``max(0, (верные − ошибочные) / всего верных)``. Это не
позволяет получить полный балл, отметив «всё подряд».
"""

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.errors import InvalidExerciseError
from engine.models import Answer


def check_choice(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Проверить одиночный выбор по ``correctIndex``."""
    correct_index = exercise.check.correctIndex
    if correct_index is None:
        raise InvalidExerciseError("choice: не задан correctIndex")
    selected = answer.selectedIndex
    ratio = 1.0 if selected is not None and selected == correct_index else 0.0
    return Outcome(ratio=ratio, correct_answer=correct_index)


def check_choice_set(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Проверить множественный выбор с частичным баллом и дедупликацией."""
    correct_indexes = exercise.check.correctIndexes
    if not correct_indexes:
        raise InvalidExerciseError("choice_set: не задан correctIndexes")
    correct = set(correct_indexes)
    selected = set(answer.selectedIndexes or [])
    matched = len(selected & correct)
    wrong = len(selected - correct)
    ratio = max(0.0, (matched - wrong) / len(correct)) if correct else 0.0
    return Outcome(
        ratio=min(1.0, ratio),
        correct_answer=sorted(correct),
    )
