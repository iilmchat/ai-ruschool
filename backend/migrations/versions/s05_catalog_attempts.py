"""s05_catalog_attempts — каталог курсов/юнитов, попытки, ответы, прогресс.

Revision ID: s05_catalog_attempts
Revises: s04_rls_isolation
Create Date: 2026-12-01

Расширяет ``lessons`` связями ``course_id``/``unit_id`` и нормализует
``slug`` до стабильного id урока (KI-013). Существующие уроки бэкфиллятся:
курсы и юниты создаются по детерминированным UUID из ``content_json``.
"""

import json
import uuid
from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "s05_catalog_attempts"
down_revision: str | None = "s04_rls_isolation"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_SUBJECT_TITLES = {
    "math": "Математика",
    "russian": "Русский язык",
    "literature": "Литература",
    "geography": "География",
    "informatics": "Информатика",
    "physics": "Физика",
    "english": "Английский язык",
    "spanish": "Испанский язык",
    "chinese": "Китайский язык",
    "french": "Французский язык",
    "german": "Немецкий язык",
}

_UNIT_TITLES = {
    ("math", 1, "numbers-1-10"): (1, "Числа от 1 до 10"),
    ("math", 1, "numbers-11-20"): (2, "Числа от 11 до 20"),
    ("math", 1, "addition-subtraction-20"): (
        3,
        "Сложение и вычитание в пределах 20",
    ),
    ("math", 1, "measurements"): (4, "Величины"),
}


def _uuid5(name: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, name))


def _course_id(subject: str, grade: int) -> str:
    return _uuid5(f"course:{subject}:{grade}")


def _unit_id(subject: str, grade: int, unit: str) -> str:
    return _uuid5(f"unit:{subject}:{grade}:{unit}")


def _decode_content(raw: Any) -> dict[str, Any]:
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            decoded = json.loads(raw)
        except json.JSONDecodeError:
            return {}
        return decoded if isinstance(decoded, dict) else {}
    return {}


def _backfill_lessons() -> None:
    """Создать курсы/юниты и связать существующие уроки (KI-013)."""
    bind = op.get_bind()
    rows = (
        bind.execute(
            sa.text("SELECT id, slug, content_json FROM lessons")
        )
        .mappings()
        .all()
    )
    courses: dict[str, dict[str, Any]] = {}
    units: dict[str, dict[str, Any]] = {}
    course_refs: dict[str, dict[str, Any]] = {}
    fallback_order: dict[tuple[str, int], int] = {}

    for row in rows:
        content = _decode_content(row["content_json"])
        subject = str(content.get("subject") or "unknown")
        grade = int(content.get("grade") or 1)
        unit_slug = str(content.get("unit") or "unknown")
        lesson_slug = str(content.get("id") or row["slug"] or row["id"])
        course_id = _course_id(subject, grade)
        unit_id = _unit_id(subject, grade, unit_slug)

        courses.setdefault(
            course_id,
            {
                "id": course_id,
                "subject": subject,
                "grade": grade,
                "title": (
                    f"{_SUBJECT_TITLES.get(subject, subject)}, {grade} класс"
                ),
            },
        )
        refs = course_refs.setdefault(course_id, {})
        raw_refs = content.get("textbookRefs", [])
        if isinstance(raw_refs, list):
            for ref in raw_refs:
                if isinstance(ref, dict):
                    refs[json.dumps(ref, sort_keys=True, ensure_ascii=False)] = ref

        canonical = _UNIT_TITLES.get((subject, grade, unit_slug))
        if canonical is not None:
            order, title = canonical
        else:
            key = (subject, grade)
            fallback_order[key] = fallback_order.get(key, 0) + 1
            order = 100 + fallback_order[key]
            title = unit_slug.replace("-", " ").capitalize() or unit_slug
        units.setdefault(
            unit_id,
            {
                "id": unit_id,
                "course_id": course_id,
                "order": order,
                "slug": unit_slug,
                "title": title,
            },
        )

        bind.execute(
            sa.text(
                "UPDATE lessons SET course_id = :course_id, "
                "unit_id = :unit_id, slug = :slug WHERE id = :lesson_id"
            ),
            {
                "course_id": course_id,
                "unit_id": unit_id,
                "slug": lesson_slug,
                "lesson_id": row["id"],
            },
        )

    for course_id, values in courses.items():
        bind.execute(
            sa.text(
                "INSERT INTO courses (id, subject, grade, version, title, "
                "textbook_refs) VALUES (:id, :subject, :grade, '1.0', :title, "
                "CAST(:refs AS jsonb)) ON CONFLICT (id) DO NOTHING"
            ),
            {
                **values,
                "refs": json.dumps(
                    list(course_refs.get(course_id, {}).values()),
                    ensure_ascii=False,
                ),
            },
        )
    for values in units.values():
        bind.execute(
            sa.text(
                "INSERT INTO units (id, course_id, \"order\", slug, title) "
                "VALUES (:id, :course_id, :order, :slug, :title) "
                "ON CONFLICT (id) DO NOTHING"
            ),
            values,
        )


def upgrade() -> None:
    """Создать каталог/попытки и расширить lessons (KI-013)."""
    op.create_table(
        "courses",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("subject", sa.Text(), nullable=False),
        sa.Column("grade", sa.Integer(), nullable=False),
        sa.Column("version", sa.Text(), nullable=False, server_default="1.0"),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column(
            "textbook_refs",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint(
            "subject", "grade", name="uq_courses_subject_grade"
        ),
        sa.CheckConstraint("grade BETWEEN 1 AND 11", name="ck_courses_grade"),
    )

    op.create_table(
        "units",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "course_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("courses.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("order", sa.Integer(), nullable=False),
        sa.Column("slug", sa.Text(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("course_id", "slug", name="uq_units_course_slug"),
    )
    op.create_index("ix_units_course", "units", ["course_id"])

    op.add_column(
        "lessons",
        sa.Column("course_id", postgresql.UUID(as_uuid=True), nullable=True),
    )
    _backfill_lessons()
    op.alter_column("lessons", "course_id", nullable=False)
    op.create_foreign_key(
        "fk_lessons_course",
        "lessons",
        "courses",
        ["course_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_lessons_unit",
        "lessons",
        "units",
        ["unit_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index("uq_lessons_slug", "lessons", ["slug"], unique=True)
    op.create_index("ix_lessons_course", "lessons", ["course_id"])

    op.create_table(
        "assignments",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "class_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("classes.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "created_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "kind IN ('classwork', 'homework')", name="ck_assignments_kind"
        ),
    )
    op.create_index("ix_assignments_class", "assignments", ["class_id"])
    op.create_index("ix_assignments_lesson", "assignments", ["lesson_id"])

    op.create_table(
        "attempts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "assignment_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("assignments.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "score", sa.Numeric(8, 2), nullable=False, server_default="0"
        ),
        sa.Column(
            "status", sa.Text(), nullable=False, server_default="in_progress"
        ),
        sa.Column(
            "started_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "status IN ('in_progress', 'finished')", name="ck_attempts_status"
        ),
    )
    op.create_index("ix_attempts_student", "attempts", ["student_id"])
    op.create_index("ix_attempts_lesson", "attempts", ["lesson_id"])
    op.create_index("ix_attempts_assignment", "attempts", ["assignment_id"])

    op.create_table(
        "answers",
        sa.Column(
            "attempt_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("attempts.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("exercise_id", sa.Text(), primary_key=True),
        sa.Column(
            "payload",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
        sa.Column("verdict", sa.Text(), nullable=False),
        sa.Column(
            "score", sa.Numeric(8, 2), nullable=False, server_default="0"
        ),
        sa.Column(
            "hints_used", sa.Integer(), nullable=False, server_default="0"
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
            "verdict IN ('correct', 'incorrect', 'partial', 'manual_review')",
            name="ck_answers_verdict",
        ),
        sa.CheckConstraint("hints_used >= 0", name="ck_answers_hints"),
    )

    op.create_table(
        "progress",
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column(
            "mastery", sa.Numeric(5, 4), nullable=False, server_default="0"
        ),
        sa.Column(
            "attempts_count", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.Column(
            "last_activity_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_progress_lesson", "progress", ["lesson_id"])


def downgrade() -> None:
    """Удалить попытки/каталог и вернуть lessons без course_id."""
    op.drop_table("progress")
    op.drop_table("answers")
    op.drop_table("attempts")
    op.drop_table("assignments")

    op.drop_index("ix_lessons_course", table_name="lessons")
    op.drop_index("uq_lessons_slug", table_name="lessons")
    op.drop_constraint("fk_lessons_unit", "lessons", type_="foreignkey")
    op.drop_constraint("fk_lessons_course", "lessons", type_="foreignkey")
    op.drop_column("lessons", "course_id")
    op.drop_table("units")
    op.drop_table("courses")
