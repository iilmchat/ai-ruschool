"""Общие DTO-утилиты API: camelCase-алиасы и строгие модели."""

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    """snake_case → camelCase для JSON-контрактов (SPEC § 1)."""
    head, *tail = value.split("_")
    return head + "".join(part.title() for part in tail)


class CamelModel(BaseModel):
    """Базовая модель: camelCase в JSON, snake_case в Python, лишние поля — 422."""

    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        extra="forbid",
    )
