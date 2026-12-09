"""DTO движка проверки: ответ ученика и вердикт (SPEC § 3, ADR-003).

``Verdict`` — единственный результат чистой функции ``check``. Поле
``correctAnswer`` заполняется только при явном разрешении политики (после
завершения попытки); ``/check`` его не раскрывает.
"""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

VerdictKind = Literal["correct", "incorrect", "partial", "manual_review"]
CorrectAnswer = str | int | float | list[str] | list[int] | list[list[str]] | None

__all__ = ["Answer", "CorrectAnswer", "Verdict", "VerdictKind"]


class Answer(BaseModel):
    """Ответ ученика в нормализованном виде.

    Поля соответствуют DTO SPEC § 3; заполняется только то, что относится к
    типу задания. Лишние служебные поля запроса (``exerciseId``, ``type``,
    ``hintsUsed``) игнорируются.
    """

    model_config = ConfigDict(extra="ignore")

    value: str | int | float | None = None
    selectedIndex: int | None = None
    selectedIndexes: list[int] | None = None
    order: list[str] | None = None
    pairs: list[list[str]] | None = None
    numerator: int | None = None
    denominator: int | None = None
    code: str | None = None

    @classmethod
    def from_raw(cls, raw: Any) -> "Answer":
        """Мягко привести произвольный вход к ``Answer`` (без исключений)."""
        if isinstance(raw, cls):
            return raw
        if isinstance(raw, dict):
            try:
                return cls.model_validate(raw)
            except (TypeError, ValueError):
                return cls()
        return cls()


class Verdict(BaseModel):
    """Вердикт engine: вердикт, балл, максимум, обратная связь на русском."""

    model_config = ConfigDict(frozen=True)

    verdict: VerdictKind
    score: float = Field(ge=0)
    maxScore: int = Field(ge=1)
    feedback: str
    correctAnswer: CorrectAnswer = None
