"""DTO попытки: батч ответов ученика (SPEC § 3, S-05)."""

from pydantic import Field

from app.base import CamelModel


class AnswerItem(CamelModel):
    """Ответ по одному заданию (поля — как в /check)."""

    exercise_id: str = Field(min_length=1)
    type: str | None = None
    value: str | int | float | None = None
    selected_index: int | None = None
    selected_indexes: list[int] | None = None
    order: list[str] | None = None
    pairs: list[list[str]] | None = None
    numerator: int | None = None
    denominator: int | None = None
    code: str | None = Field(default=None, max_length=20_480)
    hints_used: int = Field(default=0, ge=0)


class AnswersIn(CamelModel):
    """Батч ответов: от 1 до 100 заданий за запрос."""

    answers: list[AnswerItem] = Field(min_length=1, max_length=100)
