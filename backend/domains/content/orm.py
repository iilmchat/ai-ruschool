"""SQLAlchemy-представления таблиц контента (SPEC § 5, S-02/S-05).

DDL создан миграциями ``s02_lesson_content`` и ``s05_catalog_attempts``.
Каталог курсов/юнитов наполняется CLI импорта; ``lessons.slug`` хранит
стабильный id урока (KI-013).
"""

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Table,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from db.base import Base

courses = Table(
    "courses",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("subject", Text(), nullable=False),
    Column("grade", Integer(), nullable=False),
    Column("level", Text(), nullable=False, default="base"),
    Column("version", Text(), nullable=False, default="1.0"),
    Column("title", Text(), nullable=False),
    Column("textbook_refs", JSONB(), nullable=False, default=list),
    Column(
        "created_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    UniqueConstraint(
        "subject", "grade", "level", name="uq_courses_subject_grade_level"
    ),
    CheckConstraint("grade BETWEEN 1 AND 11", name="ck_courses_grade"),
    CheckConstraint(
        "level IN ('base', 'advanced')", name="ck_courses_level"
    ),
)

units = Table(
    "units",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column(
        "course_id",
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("order", Integer(), nullable=False),
    Column("slug", Text(), nullable=False),
    Column("title", Text(), nullable=False),
    Column(
        "created_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    UniqueConstraint("course_id", "slug", name="uq_units_course_slug"),
    Index("ix_units_course", "course_id"),
)

lessons = Table(
    "lessons",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column(
        "course_id",
        UUID(as_uuid=True),
        ForeignKey("courses.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column(
        "unit_id",
        UUID(as_uuid=True),
        ForeignKey("units.id", ondelete="CASCADE"),
        nullable=False,
    ),
    Column("slug", Text(), nullable=False),
    Column("title", Text(), nullable=False),
    Column("content_json", JSONB(), nullable=False),
    Column("schema_version", Integer(), nullable=False),
    Column("status", Text(), nullable=False, default="draft"),
    Column(
        "created_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    Column(
        "updated_at", DateTime(timezone=True), nullable=False, server_default=func.now()
    ),
    CheckConstraint(
        "status IN ('draft', 'review', 'published')",
        name="ck_lessons_status",
    ),
    Index("uq_lessons_slug", "slug", unique=True),
    Index("ix_lessons_course", "course_id"),
    Index("ix_lessons_unit_id", "unit_id"),
)
