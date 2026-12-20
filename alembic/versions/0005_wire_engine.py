"""wire engine

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "wire_type",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(50), nullable=False, unique=True),
        sa.Column("description", sa.String(200), nullable=True),
    )
    op.create_table(
        "cable",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("cable_type", sa.String(50), nullable=True),
    )
    op.create_table(
        "core",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "cable_id",
            sa.Integer(),
            sa.ForeignKey("cable.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("cross_section_mm2", sa.Float(), nullable=True),
        sa.Column("color", sa.String(50), nullable=True),
    )
    op.create_table(
        "wire",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "connection_id",
            sa.Integer(),
            sa.ForeignKey("connection.id", ondelete="CASCADE"),
            nullable=True,
            unique=True,
        ),
        sa.Column("wire_number", sa.String(50), nullable=False),
        sa.Column("segment_ref", sa.String(50), nullable=True),
        sa.Column("cross_section_mm2", sa.Float(), nullable=True),
        sa.Column("color", sa.String(50), nullable=True),
        sa.Column(
            "wire_type_id",
            sa.Integer(),
            sa.ForeignKey("wire_type.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.Column("from_connector", sa.String(100), nullable=True),
        sa.Column("to_connector", sa.String(100), nullable=True),
        sa.Column("length_mm", sa.Float(), nullable=True),
        sa.Column("standard", sa.String(100), nullable=True),
        sa.Column("unknown_fields", sa.String(500), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("wire")
    op.drop_table("core")
    op.drop_table("cable")
    op.drop_table("wire_type")
