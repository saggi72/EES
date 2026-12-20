"""setting key index

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-20

"""

from __future__ import annotations

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_index("ix_setting_key", "setting", ["key"])


def downgrade() -> None:
    op.drop_index("ix_setting_key", table_name="setting")
