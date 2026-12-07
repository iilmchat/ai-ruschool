"""s23_auditor_role — роль auditor (read-only аудит) и RLS-агрегаты (S-23b).

Revision ID: s23_auditor_role
Revises: s22_level_courses
Create Date: 2026-12-07

Добавляет ``auditor`` в ``ck_users_role`` (существующие пользователи не
меняются) и разрешает аудитору SELECT по ``class_members`` — только чтобы
``GET /admin/classes`` считал memberCount. Доступ к попыткам/решениям/согласиям
не расширяется.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "s23_auditor_role"
down_revision: str | None = "s22_level_courses"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

_ROLE = "current_setting('app.current_user_role', true)"


def upgrade() -> None:
    """Разрешить роль auditor и read-only SELECT class_members для счётчиков."""
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('student', 'teacher', 'parent', 'admin', 'auditor')",
    )
    op.execute("DROP POLICY IF EXISTS s23_class_members_auditor ON class_members")
    op.execute(
        "CREATE POLICY s23_class_members_auditor ON class_members "
        f"FOR SELECT USING ({_ROLE} = 'auditor')"
    )


def downgrade() -> None:
    """Убрать политику аудитора и вернуть прежний список ролей."""
    op.execute("DROP POLICY IF EXISTS s23_class_members_auditor ON class_members")
    op.drop_constraint("ck_users_role", "users", type_="check")
    op.create_check_constraint(
        "ck_users_role",
        "users",
        "role IN ('student', 'teacher', 'parent', 'admin')",
    )
