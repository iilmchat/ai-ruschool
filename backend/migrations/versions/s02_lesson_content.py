"""s02_lesson_content — таблица уроков из контент-файлов (SPEC § 5, ADR-002).

Revision ID: s02_lesson_content
Revises: s01_baseline
Create Date: 2026-11-30
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "s02_lesson_content"
down_revision: str | None = "s01_baseline"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_LESSON_STATUSES = ("draft", "review", "published")


def upgrade() -> None:
    """Создать минимальную таблицу lessons с CHECK на статус публикации."""
    op.create_table(
        "lessons",
        sa.Column("id", sa.Uuid(as_uuid=True), primary_key=True),
        # FK на units появится, когда таблица юнитов будет создана в S-05.
        sa.Column("unit_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("content_json", postgresql.JSONB(), nullable=False),
        sa.Column("schema_version", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Text(),
            nullable=False,
            server_default="draft",
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "status IN (" + ", ".join(f"'{status}'" for status in _LESSON_STATUSES) + ")",
            name="ck_lessons_status",
        ),
    )
    op.create_index("ix_lessons_unit_id", "lessons", ["unit_id"])


def downgrade() -> None:
    """Удалить таблицу lessons и её индекс."""
    op.drop_index("ix_lessons_unit_id", table_name="lessons")
    op.drop_table("lessons")
