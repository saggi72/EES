"""jig and file registry

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-20

"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0012"
down_revision = "0011"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "jig_view",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column(
            "revision_id",
            sa.Integer(),
            sa.ForeignKey("revision.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_table(
        "jig_entry",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "jig_view_id",
            sa.Integer(),
            sa.ForeignKey("jig_view.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("ecu_ref", sa.String(100), nullable=False),
        sa.Column("connector_ref", sa.String(100), nullable=False),
        sa.Column("pin_ref", sa.String(100), nullable=False),
        sa.Column("x_mm", sa.Float(), nullable=False),
        sa.Column("y_mm", sa.Float(), nullable=False),
    )
    op.create_table(
        "jig_external_net",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "jig_view_id",
            sa.Integer(),
            sa.ForeignKey("jig_view.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("net_ref", sa.String(100), nullable=False),
        sa.Column("handling", sa.String(20), nullable=False),
        sa.Column("target_ref", sa.String(100), nullable=True),
    )
    op.create_table(
        "file_record",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("role", sa.String(20), nullable=False),
        sa.Column("file_format", sa.String(20), nullable=False),
        sa.Column("path", sa.String(500), nullable=False),
        sa.Column(
            "revision_id",
            sa.Integer(),
            sa.ForeignKey("revision.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("verification_status", sa.String(20), nullable=False),
    )
    op.create_table(
        "import_export_log",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("operation", sa.String(10), nullable=False),
        sa.Column("source", sa.String(500), nullable=False),
        sa.Column("result", sa.String(20), nullable=False),
        sa.Column("timestamp", sa.String(40), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("import_export_log")
    op.drop_table("file_record")
    op.drop_table("jig_external_net")
    op.drop_table("jig_entry")
    op.drop_table("jig_view")
