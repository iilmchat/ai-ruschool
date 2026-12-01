"""s06_rls_submissions — RLS на загруженные решения (ADR-004).

Revision ID: s06_rls_submissions
Revises: s06_submissions
Create Date: 2026-12-01

Ученик видит свои загрузки; учитель — загрузки учеников своих классов;
admin — все. Ревью (UPDATE) выполняет учитель класса или admin.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "s06_rls_submissions"
down_revision: str | None = "s06_submissions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

APP_ROLE = "ruschool_app"

_UID = "NULLIF(current_setting('app.current_user_id', true), '')::uuid"
_ROLE = "current_setting('app.current_user_role', true)"


def _teacher_owns_student() -> str:
    return (
        "EXISTS ("
        "SELECT 1 FROM class_members AS cm "
        "JOIN classes AS c ON c.id = cm.class_id "
        "WHERE cm.student_id = submissions.student_id "
        f"AND c.owner_teacher_id = {_UID}"
        ")"
    )


def _access() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student()})"
    )


def upgrade() -> None:
    """Включить RLS на submissions и выдать права роли приложения."""
    op.execute(
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON submissions TO {APP_ROLE}"
    )
    op.execute("ALTER TABLE submissions ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE submissions FORCE ROW LEVEL SECURITY")
    op.execute(
        f"CREATE POLICY s06_submissions_tenant ON submissions "
        f"FOR ALL USING ({_access()}) WITH CHECK ({_access()})"
    )


def downgrade() -> None:
    """Снять RLS-политику с submissions."""
    op.execute(
        "DROP POLICY IF EXISTS s06_submissions_tenant ON submissions"
    )
    op.execute("ALTER TABLE submissions NO FORCE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE submissions DISABLE ROW LEVEL SECURITY")
