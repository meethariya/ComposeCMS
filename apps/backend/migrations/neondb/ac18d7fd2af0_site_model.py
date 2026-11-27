"""Site model

Revision ID: ac18d7fd2af0
Revises: 31f8ea1d3275
Create Date: 2026-11-13

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "ac18d7fd2af0"
down_revision: str | Sequence[str] | None = "31f8ea1d3275"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TYPE nodetype ADD VALUE IF NOT EXISTS 'SITE'")
    op.create_table(
        "sites",
        sa.Column("node_id", sa.Uuid(), nullable=False),
        sa.Column("default_locale_id", sa.Uuid(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["default_locale_id"], ["locales.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["node_id"], ["nodes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_sites_node_id"), "sites", ["node_id"], unique=True)


def downgrade() -> None:
    op.drop_index(op.f("ix_sites_node_id"), table_name="sites")
    op.drop_table("sites")
