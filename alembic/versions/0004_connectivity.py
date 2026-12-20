"""connectivity engine

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-20

Adds Net, Connection, Splice, SplicePort and extends Endpoint with the
SPLICE_PORT kind. The endpoint table is recreated with raw SQL (rename,
create, copy, drop) instead of batch mode, because Alembic batch mode applies
the target metadata naming convention to explicitly named constraints.
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None

OLD_CHECK = (
    "(kind = 'PIN' AND pin_id IS NOT NULL AND terminal_id IS NULL "
    "AND connector_id IS NULL) OR "
    "(kind = 'TERMINAL' AND terminal_id IS NOT NULL AND pin_id IS NULL "
    "AND connector_id IS NULL) OR "
    "(kind = 'CONNECTOR' AND connector_id IS NOT NULL AND pin_id IS NULL "
    "AND terminal_id IS NULL)"
)

NEW_CHECK = (
    "(kind = 'PIN' AND pin_id IS NOT NULL AND terminal_id IS NULL "
    "AND connector_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'TERMINAL' AND terminal_id IS NOT NULL AND pin_id IS NULL "
    "AND connector_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'CONNECTOR' AND connector_id IS NOT NULL AND pin_id IS NULL "
    "AND terminal_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'SPLICE_PORT' AND splice_port_id IS NOT NULL AND pin_id IS NULL "
    "AND terminal_id IS NULL AND connector_id IS NULL)"
)


def upgrade() -> None:
    op.create_table(
        "splice",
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
        "splice_port",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "splice_id",
            sa.Integer(),
            sa.ForeignKey("splice.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
    )
    op.create_table(
        "net",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Integer(),
            sa.ForeignKey("project.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("signal_name", sa.String(100), nullable=True),
    )
    # Recreate endpoint with splice_port_id and the extended kind check.
    op.execute("ALTER TABLE endpoint RENAME TO endpoint_old")
    op.create_table(
        "endpoint",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column(
            "pin_id", sa.Integer(), sa.ForeignKey("pin.id", ondelete="CASCADE"), nullable=True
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
        sa.Column(
            "splice_port_id",
            sa.Integer(),
            sa.ForeignKey("splice_port.id", ondelete="CASCADE"),
            nullable=True,
        ),
        sa.Column("display_name", sa.String(200), nullable=False),
        sa.UniqueConstraint("pin_id", name="uq_endpoint_pin_id"),
        sa.UniqueConstraint("terminal_id", name="uq_endpoint_terminal_id"),
        sa.UniqueConstraint("connector_id", name="uq_endpoint_connector_id"),
        sa.UniqueConstraint("splice_port_id", name="uq_endpoint_splice_port_id"),
        sa.CheckConstraint(NEW_CHECK, name="ck_endpoint_kind_consistent"),
    )
    op.execute(
        "INSERT INTO endpoint (id, kind, pin_id, terminal_id, connector_id, display_name) "
        "SELECT id, kind, pin_id, terminal_id, connector_id, display_name FROM endpoint_old"
    )
    op.execute("DROP TABLE endpoint_old")
    op.create_table(
        "connection",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "net_id",
            sa.Integer(),
            sa.ForeignKey("net.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "endpoint_a_id",
            sa.Integer(),
            sa.ForeignKey("endpoint.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "endpoint_b_id",
            sa.Integer(),
            sa.ForeignKey("endpoint.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "endpoint_a_id <> endpoint_b_id", name="ck_connection_distinct_endpoints"
        ),
    )


def downgrade() -> None:
    op.drop_table("connection")
    op.drop_table("net")
    # Recreate endpoint without splice_port_id; splice-port endpoints are removed.
    op.execute("DELETE FROM endpoint WHERE kind = 'SPLICE_PORT'")
    op.execute("ALTER TABLE endpoint RENAME TO endpoint_new")
    op.create_table(
        "endpoint",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("kind", sa.String(20), nullable=False),
        sa.Column(
            "pin_id", sa.Integer(), sa.ForeignKey("pin.id", ondelete="CASCADE"), nullable=True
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
        sa.CheckConstraint(OLD_CHECK, name="ck_endpoint_kind_consistent"),
    )
    op.execute(
        "INSERT INTO endpoint (id, kind, pin_id, terminal_id, connector_id, display_name) "
        "SELECT id, kind, pin_id, terminal_id, connector_id, display_name FROM endpoint_new"
    )
    op.execute("DROP TABLE endpoint_new")
    op.drop_table("splice_port")
    op.drop_table("splice")
