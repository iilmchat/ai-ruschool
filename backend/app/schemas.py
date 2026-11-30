"""Единый конверт ответов /api/v1: {success, data, message} (SPEC § 1)."""

from pydantic import BaseModel


class Envelope[DataT](BaseModel):
    """Обёртка ответа API: успех, полезные данные, сообщение."""

    success: bool = True
    data: DataT
    message: str | None = None


class ReadyzData(BaseModel):
    """Полезная нагрузка readiness-пробы /api/v1/readyz."""

    status: str
    migrationsUpToDate: bool
