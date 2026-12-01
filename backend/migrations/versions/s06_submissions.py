"""s06_submissions — загруженные решения школьников (ADR-006).

Revision ID: s06_submissions
Revises: s05_rls_attempts
Create Date: 2026-12-01

Метаданные файла и результат ревью; байты хранятся в приватном S3/MinIO.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "s06_submissions"
down_revision: str | None = "s05_rls_attempts"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Создать таблицу submissions."""
    op.create_table(
        "submissions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "student_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "attempt_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("attempts.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("exercise_id", sa.Text(), nullable=True),
        sa.Column("file_key", sa.Text(), nullable=False, unique=True),
        sa.Column("original_name", sa.Text(), nullable=False),
        sa.Column("mime", sa.Text(), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column(
            "status", sa.Text(), nullable=False, server_default="uploaded"
        ),
        sa.Column("teacher_comment", sa.Text(), nullable=True),
        sa.Column("verdict", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column("reviewed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "reviewed_by",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("users.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.CheckConstraint(
            "status IN ('uploaded', 'reviewed', 'rejected')",
            name="ck_submissions_status",
        ),
        sa.CheckConstraint(
            "verdict IS NULL OR verdict IN ('accepted', 'rejected')",
            name="ck_submissions_verdict",
        ),
        sa.CheckConstraint("size_bytes > 0", name="ck_submissions_size"),
    )
    op.create_index("ix_submissions_student", "submissions", ["student_id"])
    op.create_index("ix_submissions_attempt", "submissions", ["attempt_id"])
    op.create_index("ix_submissions_status", "submissions", ["status"])


def downgrade() -> None:
    """Удалить таблицу submissions."""
    op.drop_index("ix_submissions_status", table_name="submissions")
    op.drop_index("ix_submissions_attempt", table_name="submissions")
    op.drop_index("ix_submissions_student", table_name="submissions")
    op.drop_table("submissions")
