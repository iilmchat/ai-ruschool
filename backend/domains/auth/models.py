"""ORM-модели домена auth (SPEC § 5, ADR-005).

PK — UUID. Роль и возрастная группа хранятся строками с CHECK-ограничениями.
Ученик не имеет email (минимум ПДн) и входит по логину + инвайт-коду класса.
"""

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from db.base import Base

USER_ROLES = ("student", "teacher", "parent", "admin", "auditor")
AGE_GROUPS = ("child", "teen", "adult", "unknown")


class User(Base):
    """Пользователь платформы: ученик, учитель, родитель, админ или аудитор."""

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    role: Mapped[str] = mapped_column(Text, nullable=False)
    display_name: Mapped[str] = mapped_column(Text, nullable=False)
    email: Mapped[str | None] = mapped_column(Text, unique=True)
    login: Mapped[str | None] = mapped_column(Text, unique=True)
    password_hash: Mapped[str] = mapped_column(Text, nullable=False)
    age_group: Mapped[str] = mapped_column(Text, nullable=False, default="unknown")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "role IN ('student', 'teacher', 'parent', 'admin', 'auditor')",
            name="ck_users_role",
        ),
        CheckConstraint(
            "age_group IN ('child', 'teen', 'adult', 'unknown')",
            name="ck_users_age_group",
        ),
        CheckConstraint(
            "(role = 'student' AND login IS NOT NULL AND email IS NULL) "
            "OR (role <> 'student' AND email IS NOT NULL)",
            name="ck_users_identity",
        ),
        Index("ix_users_role", "role"),
    )


class RefreshSession(Base):
    """Refresh-сессия: opaque-токен хранится только SHA-256-хэшем."""

    __tablename__ = "refresh_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    token_hash: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    user_agent: Mapped[str | None] = mapped_column(Text)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (
        Index("ix_refresh_sessions_user", "user_id"),
        Index("ix_refresh_sessions_expires", "expires_at"),
    )
