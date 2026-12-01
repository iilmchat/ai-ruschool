"""ORM-модель загруженного решения (SPEC § 5, ADR-006).

В БД только метаданные; байты — в приватном S3/MinIO. ``file_key`` формируется
из UUID (никогда из имени пользователя). ``attempt_id``/``exercise_id``
опциональны: без них загрузка считается standalone.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

SUBMISSION_STATUSES = ("uploaded", "reviewed", "rejected")
SUBMISSION_VERDICTS = ("accepted", "rejected")


class Submission(Base):
    """Файл решения ученика и результат ревью учителя."""

    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    attempt_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("attempts.id", ondelete="SET NULL"),
    )
    exercise_id: Mapped[str | None] = mapped_column(Text)
    file_key: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    original_name: Mapped[str] = mapped_column(Text, nullable=False)
    mime: Mapped[str] = mapped_column(Text, nullable=False)
    size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        Text, nullable=False, default="uploaded"
    )
    teacher_comment: Mapped[str | None] = mapped_column(Text)
    verdict: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reviewed_by: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
    )

    __table_args__ = (
        CheckConstraint(
            "status IN ('uploaded', 'reviewed', 'rejected')",
            name="ck_submissions_status",
        ),
        CheckConstraint(
            "verdict IS NULL OR verdict IN ('accepted', 'rejected')",
            name="ck_submissions_verdict",
        ),
        CheckConstraint("size_bytes > 0", name="ck_submissions_size"),
        Index("ix_submissions_student", "student_id"),
        Index("ix_submissions_attempt", "attempt_id"),
        Index("ix_submissions_status", "status"),
    )
