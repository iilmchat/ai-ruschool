"""s19_llm_admin — LLM-провайдеры и дневное использование (S-19a, ADR-014).

Revision ID: s19_llm_admin
Revises: s06_rls_review
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "s19_llm_admin"
down_revision: str | None = "s06_rls_review"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

APP_ROLE = "ruschool_app"


def upgrade() -> None:
    """Создать llm_providers и llm_usage, выдать права роли приложения."""
    op.create_table(
        "llm_providers",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("base_url", sa.Text(), nullable=False),
        sa.Column("model", sa.Text(), nullable=False),
        sa.Column("api_key_enc", sa.Text(), nullable=True),
        sa.Column(
            "enabled", sa.Boolean(), nullable=False, server_default=sa.true()
        ),
        sa.Column(
            "priority", sa.Integer(), nullable=False, server_default="100"
        ),
        sa.Column("monthly_budget_rub", sa.Numeric(12, 2), nullable=True),
        sa.Column("monthly_token_limit", sa.BigInteger(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint(
            "kind IN ('openai', 'ollama', 'lmstudio', 'yandexgpt', 'gigachat')",
            name="ck_llm_providers_kind",
        ),
        sa.CheckConstraint("priority >= 0", name="ck_llm_providers_priority"),
        sa.CheckConstraint(
            "monthly_budget_rub IS NULL OR monthly_budget_rub >= 0",
            name="ck_llm_providers_budget",
        ),
        sa.CheckConstraint(
            "monthly_token_limit IS NULL OR monthly_token_limit >= 0",
            name="ck_llm_providers_token_limit",
        ),
    )
    op.create_index(
        "ix_llm_providers_enabled_priority",
        "llm_providers",
        ["enabled", "priority"],
    )
    op.create_index("ix_llm_providers_kind", "llm_providers", ["kind"])

    op.create_table(
        "llm_usage",
        sa.Column(
            "provider_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("llm_providers.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("day", sa.Date(), primary_key=True),
        sa.Column(
            "tokens_in", sa.BigInteger(), nullable=False, server_default="0"
        ),
        sa.Column(
            "tokens_out", sa.BigInteger(), nullable=False, server_default="0"
        ),
        sa.Column(
            "cost_rub",
            sa.Numeric(12, 4),
            nullable=False,
            server_default="0",
        ),
        sa.Column(
            "calls", sa.Integer(), nullable=False, server_default="0"
        ),
        sa.CheckConstraint("tokens_in >= 0", name="ck_llm_usage_tokens_in"),
        sa.CheckConstraint("tokens_out >= 0", name="ck_llm_usage_tokens_out"),
        sa.CheckConstraint("cost_rub >= 0", name="ck_llm_usage_cost"),
        sa.CheckConstraint("calls >= 0", name="ck_llm_usage_calls"),
    )
    op.create_index("ix_llm_usage_day", "llm_usage", ["day"])
    op.execute(
        f"GRANT SELECT, INSERT, UPDATE, DELETE ON llm_providers, llm_usage "
        f"TO {APP_ROLE}"
    )


def downgrade() -> None:
    """Удалить таблицы провайдеров и использования."""
    op.drop_table("llm_usage")
    op.drop_table("llm_providers")
