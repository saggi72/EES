"""industrial

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0011"
down_revision = "0010"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "schematic_sheet",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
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
        "cross_reference",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("from_ref", sa.String(100), nullable=False),
        sa.Column("to_ref", sa.String(100), nullable=False),
    )
    op.create_table(
        "plc_module",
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
        "io_channel",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "module_id",
            sa.Integer(),
            sa.ForeignKey("plc_module.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("field_device_ref", sa.String(100), nullable=True),
        sa.Column("terminal_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "field_device",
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
        "terminal_strip",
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
        "jumper",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("from_terminal_ref", sa.String(100), nullable=False),
        sa.Column("to_terminal_ref", sa.String(100), nullable=False),
    )
    op.create_table(
        "terminal_plan_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("strip_name", sa.String(100), nullable=False),
        sa.Column("terminal_name", sa.String(100), nullable=False),
        sa.Column("wire_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "cabinet",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("width_mm", sa.Float(), nullable=False),
        sa.Column("height_mm", sa.Float(), nullable=False),
        sa.Column("depth_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "rail",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cabinet_id",
            sa.Integer(),
            sa.ForeignKey("cabinet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("length_mm", sa.Float(), nullable=False),
        sa.Column("y_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "duct",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cabinet_id",
            sa.Integer(),
            sa.ForeignKey("cabinet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("length_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "placed_device",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cabinet_id",
            sa.Integer(),
            sa.ForeignKey("cabinet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("device_ref", sa.String(100), nullable=False),
        sa.Column("x_mm", sa.Float(), nullable=False),
        sa.Column("y_mm", sa.Float(), nullable=False),
        sa.Column("z_mm", sa.Float(), nullable=False),
        sa.Column("width_mm", sa.Float(), nullable=False),
        sa.Column("height_mm", sa.Float(), nullable=False),
        sa.Column("depth_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "clearance_result",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cabinet_id",
            sa.Integer(),
            sa.ForeignKey("cabinet.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("device_a_ref", sa.String(100), nullable=False),
        sa.Column("device_b_ref", sa.String(100), nullable=False),
        sa.Column("clearance_mm", sa.Float(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
    )
    op.create_table(
        "drilling_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("device_ref", sa.String(100), nullable=False),
        sa.Column("x_mm", sa.Float(), nullable=False),
        sa.Column("y_mm", sa.Float(), nullable=False),
        sa.Column("diameter_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "cut_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("item_kind", sa.String(20), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("length_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "label_item",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("target_ref", sa.String(100), nullable=False),
        sa.Column("text", sa.String(200), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("label_item")
    op.drop_table("cut_item")
    op.drop_table("drilling_item")
    op.drop_table("clearance_result")
    op.drop_table("placed_device")
    op.drop_table("duct")
    op.drop_table("rail")
    op.drop_table("cabinet")
    op.drop_table("terminal_plan_item")
    op.drop_table("jumper")
    op.drop_table("terminal_strip")
    op.drop_table("field_device")
    op.drop_table("io_channel")
    op.drop_table("plc_module")
    op.drop_table("cross_reference")
    op.drop_table("schematic_sheet")
