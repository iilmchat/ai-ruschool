"""s06_rls_review — разрешить учителю класса обновлять попытку/ответ/прогресс.

Revision ID: s06_rls_review
Revises: s06_rls_submissions
Create Date: 2026-12-01

Ревью решения `manual_review` обновляет ответ, балл попытки и mastery. Политики
S-05 разрешали запись только ученику (`WITH CHECK student_id = uid`), поэтому
учитель класса получает право UPDATE для учеников своих классов. Чтение
(``USING``) не меняется: чужие данные по-прежнему скрыты.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "s06_rls_review"
down_revision: str | None = "s06_rls_submissions"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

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


def _attempts_using() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('attempts')})"
    )


def _attempts_check() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('attempts')})"
    )


def _answers_using() -> str:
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
        "WHERE a.id = answers.attempt_id "
        f"AND (a.student_id = {_UID} OR {_teacher_owns_student('a')})"
        "))"
    )


def _progress_using() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('progress')} "
        "OR EXISTS ("
        "SELECT 1 FROM parent_links AS pl "
        f"WHERE pl.parent_id = {_UID} AND pl.student_id = progress.student_id"
        "))"
    )


def _progress_check() -> str:
    return (
        f"({_ROLE} = 'admin' OR student_id = {_UID} "
        f"OR {_teacher_owns_student('progress')})"
    )


def _replace_policy(table: str, using: str, check: str) -> None:
    op.execute(f"DROP POLICY IF EXISTS s05_{table}_tenant ON {table}")
    op.execute(
        f"CREATE POLICY s05_{table}_tenant ON {table} "
        f"FOR ALL USING ({using}) WITH CHECK ({check})"
    )


def upgrade() -> None:
    """Расширить WITH CHECK политик attempts/answers/progress для учителя."""
    _replace_policy("attempts", _attempts_using(), _attempts_check())
    _replace_policy("answers", _answers_using(), _answers_check())
    _replace_policy("progress", _progress_using(), _progress_check())


def downgrade() -> None:
    """Вернуть запись только ученику (как в S-05)."""
    _replace_policy(
        "attempts",
        _attempts_using(),
        f"({_ROLE} = 'admin' OR student_id = {_UID})",
    )
    _replace_policy(
        "answers",
        _answers_using(),
        f"({_ROLE} = 'admin' OR EXISTS ("
        "SELECT 1 FROM attempts AS a "
        f"WHERE a.id = answers.attempt_id AND a.student_id = {_UID}"
        "))",
    )
    _replace_policy(
        "progress",
        _progress_using(),
        f"({_ROLE} = 'admin' OR student_id = {_UID})",
    )
