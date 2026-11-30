"""Движок проверки заданий: чистые детерминированные функции без I/O (ADR-003).

Публичный контракт — ``check(exercise, answer, hints_used) -> Verdict``.
"""

from engine.models import Answer, CorrectAnswer, Verdict, VerdictKind
from engine.service import check

__all__ = ["Answer", "CorrectAnswer", "Verdict", "VerdictKind", "check"]
