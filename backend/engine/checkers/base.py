"""Общий результат чекера: доля верных элементов и эталонный ответ."""

from dataclasses import dataclass

from engine.models import CorrectAnswer

__all__ = ["Outcome"]


@dataclass(frozen=True, slots=True)
class Outcome:
    """Результат чекера до применения баллов и подсказок.

    ``ratio`` — доля зачтённых элементов от 0 до 1; ``manual`` помечает
    задания, которые нельзя оценить автоматически (ревью учителя).
    """

    ratio: float
    correct_answer: CorrectAnswer = None
    manual: bool = False
