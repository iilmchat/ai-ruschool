"""s20_llm_extra — дополнительные настройки LLM-провайдера (S-20a).

Revision ID: s20_llm_extra
Revises: s19_llm_admin
Create Date: 2026-12-04

``extra`` JSONB: folder_id/IAM для YandexGPT, scope/настройки GigaChat и др.
Секреты в ``extra`` не хранятся (только неконфиденциальные параметры).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "s20_llm_extra"
down_revision: str | None = "s19_llm_admin"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Добавить llm_providers.extra (JSONB, default {})."""
    op.add_column(
        "llm_providers",
        sa.Column(
            "extra",
            postgresql.JSONB(),
            nullable=False,
            server_default=sa.text("'{}'::jsonb"),
        ),
    )


def downgrade() -> None:
    """Удалить llm_providers.extra."""
    op.drop_column("llm_providers", "extra")
