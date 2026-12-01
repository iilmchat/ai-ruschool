"""s05_rls_attempts — RLS на попытки, ответы и прогресс (ADR-004).

Revision ID: s05_rls_attempts
Revises: s05_catalog_attempts
Create Date: 2026-12-01

Политики: ученик видит свои строки, учитель — учеников своих классов,
родитель — прогресс связанного ребёнка (только ``progress``), admin — всё.
Пишут попытки/ответы/прогресс только ученик (и admin); ``answers`` наследует
доступ от попытки.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "s05_rls_attempts"
down_revision: str | None = "s05_catalog_attempts"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

APP_ROLE = "ruschool_app"

_UID = "NULLIF(current_setting('app.current_user_id', true), '')::uuid"
_ROLE = "current_setting('app.current_user_role', true)"


def _teacher_owns_student(table: str) -> str:
    return (
        "EXISTS ("
        "SELECT 1 FROM class_members AS cm "
        "JOIN classes AS c ON c.id = cm.class_id "
        f"WHERE cm.student_id = {table}.student_id "
        f"AND c.owner_teacher_id = {_UID}"
        ")"
    )


def _attempts_access() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('attempts')})"
    )


def _attempts_check() -> str:
    return f"({_ROLE} = 'admin' OR student_id = {_UID})"


def _answers_access() -> str:
    return (
        f"({_ROLE} = 'admin' OR EXISTS ("
        "SELECT 1 FROM attempts AS a "
        "WHERE a.id = answers.attempt_id "
        f"AND (a.student_id = {_UID} OR {_teacher_owns_student('a')})"
        "))"
    )


def _answers_check() -> str:
    return (
        f"({_ROLE} = 'admin' OR EXISTS ("
        "SELECT 1 FROM attempts AS a "
        f"WHERE a.id = answers.attempt_id AND a.student_id = {_UID}"
        "))"
    )


def _progress_access() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('progress')} "
        "OR EXISTS ("
        "SELECT 1 FROM parent_links AS pl "
        f"WHERE pl.parent_id = {_UID} AND pl.student_id = progress.student_id"
        "))"
    )


def _progress_check() -> str:
    return f"({_ROLE} = 'admin' OR student_id = {_UID})"


def upgrade() -> None:
    """Включить RLS на attempts/answers/progress и выдать права роли."""
    op.execute(
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON attempts, answers, progress "
        f"TO {APP_ROLE}"
    )
    policies = {
        "attempts": (_attempts_access(), _attempts_check()),
        "answers": (_answers_access(), _answers_check()),
        "progress": (_progress_access(), _progress_check()),
    }
    for table, (using, check) in policies.items():
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY s05_{table}_tenant ON {table} "
            f"FOR ALL USING ({using}) WITH CHECK ({check})"
        )


def downgrade() -> None:
    """Снять RLS-политики с attempts/answers/progress."""
    for table in ("progress", "answers", "attempts"):
        op.execute(f"DROP POLICY IF EXISTS s05_{table}_tenant ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")
