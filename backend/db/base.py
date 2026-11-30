"""Базовый класс моделей SQLAlchemy (общая metadata для Alembic)."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Общий базовый класс доменных моделей (таблицы появятся с S-02)."""
