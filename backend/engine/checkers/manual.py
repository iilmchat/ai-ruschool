"""Чекер ручной проверки: автооценки нет, вердикт ``manual_review``."""

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.models import Answer


def check_manual(exercise: Exercise, answer: Answer, subject: str) -> Outcome:
    """Вернуть ручной вердикт без автоматической оценки ответа."""
    return Outcome(ratio=0.0, correct_answer=None, manual=True)
