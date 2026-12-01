"""ORM-модели согласий и связей родитель↔ученик (SPEC § 5, KI-007).

Согласие хранится историей: отзыв выставляет ``revoked_at`` и не удаляет
строку. Действующее согласие — ``granted_at IS NOT NULL AND revoked_at IS NULL``.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

CONSENT_SCOPES = ("personal_data", "media")


class ParentLink(Base):
    """Связь родителя с учеником; создаётся до выдачи согласия."""

    __tablename__ = "parent_links"

    parent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )


class Consent(Base):
    """Родительское согласие на обработку данных ученика по scope."""

    __tablename__ = "consents"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    parent_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    student_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    scope: Mapped[str] = mapped_column(Text, nullable=False)
    granted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        UniqueConstraint(
            "parent_id", "student_id", "scope", name="uq_consents_parent_student_scope"
        ),
        CheckConstraint(
            "scope IN ('personal_data', 'media')", name="ck_consents_scope"
        ),
        Index("ix_consents_student", "student_id"),
        Index("ix_consents_parent", "parent_id"),
    )
