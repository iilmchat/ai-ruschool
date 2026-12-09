"""Чистая функция проверки задания (ADR-003).

``check`` не выполняет I/O, не использует случайность и не вызывает ``eval``.
Балл: ``points`` × доля верных элементов, затем −25 % за каждую подсказку
(не ниже 0). ``correctAnswer`` раскрывается только при ``reveal_answer=True``
(политика после завершения попытки).
"""

from collections.abc import Callable, Mapping
from typing import Any, Final

from domains.content.models import Exercise
from engine.checkers.base import Outcome
from engine.checkers.choice import check_choice, check_choice_set
from engine.checkers.expression import check_expression
from engine.checkers.fraction import check_fraction
from engine.checkers.manual import check_manual
from engine.checkers.matching import check_matching
from engine.checkers.numeric import check_numeric
from engine.checkers.ordering import check_ordering
from engine.checkers.text import check_text
from engine.errors import UnsupportedCheckKindError
from engine.models import Answer, CorrectAnswer, Verdict, VerdictKind

Checker = Callable[[Exercise, Answer, str], Outcome]

_HINT_PENALTY: Final[float] = 0.25
_CHECKERS: Final[dict[str, Checker]] = {
    "choice": check_choice,
    "choice_set": check_choice_set,
    "numeric": check_numeric,
    "fraction": check_fraction,
    "order": check_ordering,
    "matching": check_matching,
    "text": check_text,
    "manual": check_manual,
    "expression": check_expression,
}
_FEEDBACK: Final[dict[str, str]] = {
    "correct": "Верно!",
    "incorrect": "Неверно. Попробуйте ещё раз.",
    "partial": "Частично верно: зачтены не все элементы.",
    "manual_review": "Решение отправлено на проверку учителем.",
}


def check(
    exercise: Exercise,
    answer: Answer | Mapping[str, Any] | None = None,
    hints_used: int = 0,
    *,
    subject: str = "math",
    reveal_answer: bool = False,
) -> Verdict:
    """Проверить ответ ученика и вернуть детерминированный ``Verdict``.

    ``subject`` нужен текстовому чекеру для политики ё/е; ``reveal_answer``
    управляет раскрытием эталонного ответа — вызывающий код включает его
    только по политике после завершения попытки.
    """
    checker = _CHECKERS.get(exercise.check.kind)
    if checker is None:
        raise UnsupportedCheckKindError(exercise.check.kind)

    outcome = checker(exercise, Answer.from_raw(answer), subject)
    return make_verdict(
        exercise,
        outcome.ratio,
        hints_used,
        correct_answer=outcome.correct_answer,
        reveal_answer=reveal_answer,
        manual=outcome.manual,
    )


def make_verdict(
    exercise: Exercise,
    ratio: float,
    hints_used: int = 0,
    *,
    correct_answer: CorrectAnswer = None,
    reveal_answer: bool = False,
    manual: bool = False,
) -> Verdict:
    """Собрать Verdict из доли верных элементов (для sync/async чекеров).

    Используется чистым engine и серверным code-чекером (sandbox), чтобы
    баллы/штрафы/раскрытие ответа считались одинаково.
    """
    outcome = Outcome(
        ratio=ratio, correct_answer=correct_answer, manual=manual
    )
    verdict, base_score = _evaluate(outcome, exercise.points)
    factor = max(0.0, 1.0 - _HINT_PENALTY * max(0, hints_used))
    score = round(base_score * factor, 4)
    return Verdict(
        verdict=verdict,
        score=score,
        maxScore=exercise.points,
        feedback=_FEEDBACK[verdict],
        correctAnswer=outcome.correct_answer if reveal_answer else None,
    )


def feedback_for(kind: str) -> str:
    """Безопасное сообщение для вердикта (без раскрытия эталона)."""
    return _FEEDBACK.get(kind, _FEEDBACK["incorrect"])


def _evaluate(outcome: Outcome, points: int) -> tuple[VerdictKind, float]:
    """Определить вердикт и базовый балл (до штрафа за подсказки)."""
    if outcome.manual:
        return "manual_review", 0.0
    if outcome.ratio >= 1.0:
        return "correct", float(points)
    if outcome.ratio <= 0.0:
        return "incorrect", 0.0
    return "partial", points * outcome.ratio
