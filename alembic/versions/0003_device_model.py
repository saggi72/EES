"""device engineering model

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "part",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("part_number", sa.String(100), nullable=False),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column(
            "verification_status", sa.String(20), nullable=False, server_default="UNVERIFIED"
        ),
        sa.Column("source", sa.String(200), nullable=True),
        sa.UniqueConstraint("part_number", name="uq_part_part_number"),
    )
    op.create_table(
        "device",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column(
            "part_id",
            sa.Integer(),
            sa.ForeignKey("part.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_table(
        "connector",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "device_id",
            sa.Integer(),
            sa.ForeignKey("device.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column(
            "part_id",
            sa.Integer(),
            sa.ForeignKey("part.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_table(
        "terminal",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "connector_id",
            sa.Integer(),
            sa.ForeignKey("connector.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("position", sa.Integer(), nullable=True),
    )
    op.create_table(
        "pin",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "connector_id",
            sa.Integer(),
            sa.ForeignKey("connector.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("position", sa.Integer(), nullable=True),
    )
    op.create_table(
        "endpoint",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column(
            "pin_id",
            sa.Integer(),
            sa.ForeignKey("pin.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "terminal_id",
            sa.Integer(),
            sa.ForeignKey("terminal.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column(
            "connector_id",
            sa.Integer(),
            sa.ForeignKey("connector.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.UniqueConstraint("pin_id", name="uq_endpoint_pin_id"),
        sa.UniqueConstraint("terminal_id", name="uq_endpoint_terminal_id"),
        sa.UniqueConstraint("connector_id", name="uq_endpoint_connector_id"),
        sa.CheckConstraint(
            "(kind = 'PIN' AND pin_id IS NOT NULL AND terminal_id IS NULL "
            "AND connector_id IS NULL) OR "
            "(kind = 'TERMINAL' AND terminal_id IS NOT NULL AND pin_id IS NULL "
            "AND connector_id IS NULL) OR "
            "(kind = 'CONNECTOR' AND connector_id IS NOT NULL AND pin_id IS NULL "
            "AND terminal_id IS NULL)",
            name="ck_endpoint_kind_consistent",
        ),
    )


def downgrade() -> None:
    op.drop_table("endpoint")
    op.drop_table("pin")
    op.drop_table("terminal")
    op.drop_table("connector")
    op.drop_table("device")
    op.drop_table("part")
