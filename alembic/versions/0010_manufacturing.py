"""manufacturing

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0010"
down_revision = "0009"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "manufacturing_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("item_type", sa.String(30), nullable=False),
        sa.Column("engineering_ref", sa.String(100), nullable=False),
        sa.Column(
            "revision_id",
            sa.Integer(),
            sa.ForeignKey("revision.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("verification_status", sa.String(20), nullable=False),
    )
    op.create_table(
        "verification_record",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "revision_id",
            sa.Integer(),
            sa.ForeignKey("revision.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("profile", sa.String(100), nullable=False),
        sa.Column("machine", sa.String(100), nullable=True),
        sa.Column("status", sa.String(20), nullable=False),
    )
    op.create_table(
        "cut_list_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "wire_id",
            sa.Integer(),
            sa.ForeignKey("wire.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("length_mm", sa.Float(), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
    )
    op.create_table(
        "processing_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "wire_id",
            sa.Integer(),
            sa.ForeignKey("wire.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("process_type", sa.String(20), nullable=False),
        sa.Column("end", sa.String(10), nullable=False),
        sa.Column("value_mm", sa.Float(), nullable=True),
    )
    op.create_table(
        "bom_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("part_number", sa.String(100), nullable=False),
        sa.Column("description", sa.String(200), nullable=True),
        sa.Column("quantity", sa.Integer(), nullable=False),
    )
    op.create_table(
        "instruction",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("step_number", sa.Integer(), nullable=False),
        sa.Column("text", sa.String(1000), nullable=False),
    )
    op.create_table(
        "inspection_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("check_text", sa.String(500), nullable=False),
        sa.Column("result", sa.String(20), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("inspection_item")
    op.drop_table("instruction")
    op.drop_table("bom_item")
    op.drop_table("processing_item")
    op.drop_table("cut_list_item")
    op.drop_table("verification_record")
    op.drop_table("manufacturing_item")
