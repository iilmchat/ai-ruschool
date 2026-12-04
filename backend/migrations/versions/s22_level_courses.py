"""s22_level_courses — уровневые курсы base/advanced (S-22a, ADR-015).

Revision ID: s22_level_courses
Revises: s20_llm_extra
Create Date: 2026-12-04

Добавляет courses.level (backfill base) и заменяет уникальность
(subject, grade) на (subject, grade, level). Идентификаторы base-курсов
не меняются; existing lessons/assignments/attempts не затрагиваются.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "s22_level_courses"
down_revision: str | None = "s20_llm_extra"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Добавить level в courses и новую уникальность."""
    op.add_column(
        "courses",
        sa.Column(
            "level", sa.Text(), nullable=False, server_default="base"
        ),
    )
    op.create_check_constraint(
        "ck_courses_level", "courses", "level IN ('base', 'advanced')"
    )
    op.drop_constraint("uq_courses_subject_grade", "courses", type_="unique")
    op.create_unique_constraint(
        "uq_courses_subject_grade_level",
        "courses",
        ["subject", "grade", "level"],
    )


def downgrade() -> None:
    """Вернуть уникальность (subject, grade) и удалить level."""
    op.drop_constraint(
        "uq_courses_subject_grade_level", "courses", type_="unique"
    )
    op.create_unique_constraint(
        "uq_courses_subject_grade", "courses", ["subject", "grade"]
    )
    op.drop_constraint("ck_courses_level", "courses", type_="check")
    op.drop_column("courses", "level")
