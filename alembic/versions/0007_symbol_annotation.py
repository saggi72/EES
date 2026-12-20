"""symbol & annotation

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "symbol_def",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False, unique=True),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("geometry", sa.String(2000), nullable=False),
        sa.Column("verification_status", sa.String(20), nullable=False),
    )
    op.create_table(
        "symbol_instance",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "sheet_id",
            sa.Integer(),
            sa.ForeignKey("sheet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "symbol_def_id",
            sa.Integer(),
            sa.ForeignKey("symbol_def.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("x", sa.Float(), nullable=False),
        sa.Column("y", sa.Float(), nullable=False),
        sa.Column("rotation", sa.Float(), nullable=False),
        sa.Column("device_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "text_style",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("font", sa.String(100), nullable=False),
        sa.Column("height_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "dimension",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "sheet_id",
            sa.Integer(),
            sa.ForeignKey("sheet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("x1", sa.Float(), nullable=False),
        sa.Column("y1", sa.Float(), nullable=False),
        sa.Column("x2", sa.Float(), nullable=False),
        sa.Column("y2", sa.Float(), nullable=False),
        sa.Column("text", sa.String(100), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("dimension")
    op.drop_table("text_style")
    op.drop_table("symbol_instance")
    op.drop_table("symbol_def")
