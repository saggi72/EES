"""automotive core

Revision ID: 0008
Revises: 0007
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0008"
down_revision = "0007"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "ecu",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column(
            "device_id",
            sa.Integer(),
            sa.ForeignKey("device.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_table(
        "ecu_pin_assignment",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "ecu_id",
            sa.Integer(),
            sa.ForeignKey("ecu.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("pin_ref", sa.String(100), nullable=False),
        sa.Column("signal_name", sa.String(100), nullable=False),
    )
    op.create_table(
        "power_source",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("voltage_class", sa.String(10), nullable=False),
    )
    op.create_table(
        "power_net",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "net_id",
            sa.Integer(),
            sa.ForeignKey("net.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("voltage_class", sa.String(10), nullable=False),
        sa.Column("voltage_v", sa.Float(), nullable=True),
    )
    op.create_table(
        "fuse",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("rating_a", sa.Float(), nullable=True),
        sa.Column("terminal_in_ref", sa.String(100), nullable=True),
        sa.Column("terminal_out_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "relay",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("coil_terminal_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "bus",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(50), nullable=False),
        sa.Column("bus_type", sa.String(10), nullable=False),
    )
    op.create_table(
        "network_node",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "bus_id",
            sa.Integer(),
            sa.ForeignKey("bus.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column(
            "ecu_id",
            sa.Integer(),
            sa.ForeignKey("ecu.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_table(
        "gateway",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column(
            "bus_a_id",
            sa.Integer(),
            sa.ForeignKey("bus.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column(
            "bus_b_id",
            sa.Integer(),
            sa.ForeignKey("bus.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )


def downgrade() -> None:
    op.drop_table("gateway")
    op.drop_table("network_node")
    op.drop_table("bus")
    op.drop_table("relay")
    op.drop_table("fuse")
    op.drop_table("power_net")
    op.drop_table("power_source")
    op.drop_table("ecu_pin_assignment")
    op.drop_table("ecu")
