"""harness

Revision ID: 0009
Revises: 0008
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0009"
down_revision = "0008"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "harness",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "branch",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "harness_id",
            sa.Integer(),
            sa.ForeignKey("harness.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "clip",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "branch_id",
            sa.Integer(),
            sa.ForeignKey("branch.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "fixing_point",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "branch_id",
            sa.Integer(),
            sa.ForeignKey("branch.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "wire_branch_assignment",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "wire_id",
            sa.Integer(),
            sa.ForeignKey("wire.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "branch_id",
            sa.Integer(),
            sa.ForeignKey("branch.id", ondelete="CASCADE"),
            nullable=False,
        ),
    )
    op.create_table(
        "route",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "branch_id",
            sa.Integer(),
            sa.ForeignKey("branch.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("points", sa.String(4000), nullable=False),
        sa.Column("length_mm", sa.Float(), nullable=True),
    )
    op.create_table(
        "harness_drawing",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "harness_id",
            sa.Integer(),
            sa.ForeignKey("harness.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "sheet_id",
            sa.Integer(),
            sa.ForeignKey("sheet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "harness_table",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "harness_drawing_id",
            sa.Integer(),
            sa.ForeignKey("harness_drawing.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("table_type", sa.String(20), nullable=False),
        sa.Column("content", sa.String(4000), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("harness_table")
    op.drop_table("harness_drawing")
    op.drop_table("route")
    op.drop_table("wire_branch_assignment")
    op.drop_table("fixing_point")
    op.drop_table("clip")
    op.drop_table("branch")
    op.drop_table("harness")
