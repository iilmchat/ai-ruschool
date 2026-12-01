"""ORM-модель назначения урока классу (SPEC § 5, S-05).

Назначение связывает класс и урок, имеет вид ``classwork``/``homework`` и
опциональный срок ``due_at``. Создаёт только владелец класса (проверка BOLA в
сервисе); RLS для назначений не требуется — доступ фильтруется API-запросами.
"""

import uuid
from datetime import datetime

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

ASSIGNMENT_KINDS = ("classwork", "homework")


class Assignment(Base):
    """Назначение урока классу."""

    __tablename__ = "assignments"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    class_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("classes.id", ondelete="CASCADE"),
        nullable=False,
    )
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
    )
    kind: Mapped[str] = mapped_column(Text, nullable=False)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_by: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "kind IN ('classwork', 'homework')", name="ck_assignments_kind"
        ),
        Index("ix_assignments_class", "class_id"),
        Index("ix_assignments_lesson", "lesson_id"),
    )
