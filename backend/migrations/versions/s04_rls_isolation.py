"""s04_rls_isolation — PostgreSQL RLS для данных учеников (ADR-004).

Revision ID: s04_rls_isolation
Revises: s04_core_schema
Create Date: 2026-12-01

Политики читают ``app.current_user_id`` / ``app.current_user_role``, которые
``db.session`` ставит транзакционно-локально через ``set_config``. Приложение
переключается на непривилегированную роль ``ruschool_app``: владелец схемы —
суперпользователь и иначе обходил бы RLS.

Политики включены на ``class_members``, ``parent_links``, ``consents`` —
таблицах с данными ученика, существующих в S-04. ``attempts``/``submissions``
получат политики в спринтах S-05/S-06 вместе с таблицами.
"""

from collections.abc import Sequence

from alembic import op

revision: str = "s04_rls_isolation"
down_revision: str | None = "s04_core_schema"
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


def _class_members_access() -> str:
    return (
        f"({_ROLE} = 'admin' "
        f"OR student_id = {_UID} "
        "OR EXISTS ("
        "SELECT 1 FROM classes AS c "
        "WHERE c.id = class_members.class_id "
        f"AND c.owner_teacher_id = {_UID}"
        "))"
    )


def _parent_links_access() -> str:
    return (
        f"({_ROLE} = 'admin' "
        f"OR parent_id = {_UID} "
        f"OR student_id = {_UID} "
        f"OR {_teacher_owns_student('parent_links')})"
    )


def _consents_access() -> str:
    return (
        f"({_ROLE} = 'admin' "
        f"OR parent_id = {_UID} "
        f"OR student_id = {_UID} "
        f"OR {_teacher_owns_student('consents')})"
    )


def upgrade() -> None:
    """Создать роль приложения, выдать права и включить RLS-политики."""
    op.execute(
        f"""
        DO $$
        BEGIN
            IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = '{APP_ROLE}') THEN
                CREATE ROLE {APP_ROLE} NOLOGIN NOBYPASSRLS;
            END IF;
        END
        $$;
        """
    )
    op.execute(f"GRANT USAGE ON SCHEMA public TO {APP_ROLE}")
    op.execute(
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES "
        f"IN SCHEMA public TO {APP_ROLE}"
    )
    op.execute(
        f"GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO {APP_ROLE}"
    )
    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO {APP_ROLE}"
    )
    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        f"GRANT USAGE, SELECT ON SEQUENCES TO {APP_ROLE}"
    )

    policies = {
        "class_members": (_class_members_access(), _class_members_access()),
        "parent_links": (
            _parent_links_access(),
            f"({_ROLE} = 'admin' OR parent_id = {_UID})",
        ),
        "consents": (
            _consents_access(),
            f"({_ROLE} = 'admin' OR parent_id = {_UID})",
        ),
    }
    for table, (using, check) in policies.items():
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"CREATE POLICY s04_{table}_tenant ON {table} "
            f"FOR ALL USING ({using}) WITH CHECK ({check})"
        )


def downgrade() -> None:
    """Снять политики и права роли приложения."""
    for table in ("consents", "parent_links", "class_members"):
        op.execute(f"DROP POLICY IF EXISTS s04_{table}_tenant ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        f"REVOKE ALL ON TABLES FROM {APP_ROLE}"
    )
    op.execute(
        f"ALTER DEFAULT PRIVILEGES IN SCHEMA public "
        f"REVOKE ALL ON SEQUENCES FROM {APP_ROLE}"
    )
    op.execute(f"DROP OWNED BY {APP_ROLE}")
    op.execute(f"DROP ROLE IF EXISTS {APP_ROLE}")
