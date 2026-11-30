"""SQLAlchemy-представление таблицы lessons (SPEC § 5).

DDL живёт в миграции ``s02_lesson_content``; здесь описание нужно только CLI
импорта и тестам. FK на ``units`` добавится вместе с таблицей юнитов в S-05.
"""

from sqlalchemy import CheckConstraint, Column, DateTime, Integer, Table, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

from db.base import Base

lessons = Table(
    "lessons",
    Base.metadata,
    Column("id", UUID(as_uuid=True), primary_key=True),
    Column("unit_id", UUID(as_uuid=True), nullable=False),
    Column("slug", Text(), nullable=False),
    Column("title", Text(), nullable=False),
    Column("content_json", JSONB(), nullable=False),
    Column("schema_version", Integer(), nullable=False),
    Column("status", Text(), nullable=False, default="draft"),
    Column("created_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    Column("updated_at", DateTime(timezone=True), nullable=False, server_default=func.now()),
    CheckConstraint(
        "status IN ('draft', 'review', 'published')",
        name="ck_lessons_status",
    ),
)
