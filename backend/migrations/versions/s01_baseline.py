"""s01_baseline — базовая ревизия: пустая схема, точка отсчёта графа миграций.

Revision ID: s01_baseline
Revises:
Create Date: 2026-11-30
"""

from collections.abc import Sequence

revision: str = "s01_baseline"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Базовая миграция: доменные таблицы появятся с S-02 (контент-схема)."""


def downgrade() -> None:
    """Откат базовой ревизии: изменений нет."""
