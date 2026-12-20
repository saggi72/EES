"""SC-04 Electrical Connectivity Graph models (M04 · WP4.1, WP4.2).

Owns Net, Connection and Splice/SplicePort. A Connection references exactly
two concrete endpoints (REQ-FR-003); a Splice is a separate technical node
with its own ports (REQ-FR-005).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base

if TYPE_CHECKING:
    from msees.shared.endpoints.models import Endpoint


class Net(Base):
    """A logical net grouping connections of one signal."""

    __tablename__ = "net"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    signal_name: Mapped[str | None] = mapped_column(String(100), default=None)
    connections: Mapped[list[Connection]] = relationship(
        back_populates="net", cascade="all, delete-orphan", passive_deletes=True
    )


class Connection(Base):
    """A connection between two concrete endpoints (REQ-FR-003)."""

    __tablename__ = "connection"
    __table_args__ = (CheckConstraint("endpoint_a_id <> endpoint_b_id", name="distinct_endpoints"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    net_id: Mapped[int] = mapped_column(ForeignKey("net.id", ondelete="CASCADE"))
    endpoint_a_id: Mapped[int] = mapped_column(ForeignKey("endpoint.id", ondelete="CASCADE"))
    endpoint_b_id: Mapped[int] = mapped_column(ForeignKey("endpoint.id", ondelete="CASCADE"))
    net: Mapped[Net] = relationship(back_populates="connections")
    endpoint_a: Mapped[Endpoint] = relationship(foreign_keys=[endpoint_a_id])
    endpoint_b: Mapped[Endpoint] = relationship(foreign_keys=[endpoint_b_id])


class Splice(Base):
    """A splice node with its own ports (REQ-FR-005)."""

    __tablename__ = "splice"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    ports: Mapped[list[SplicePort]] = relationship(
        back_populates="splice", cascade="all, delete-orphan", passive_deletes=True
    )


class SplicePort(Base):
    """A port of a splice; each port has one endpoint identity."""

    __tablename__ = "splice_port"

    id: Mapped[int] = mapped_column(primary_key=True)
    splice_id: Mapped[int] = mapped_column(ForeignKey("splice.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    splice: Mapped[Splice] = relationship(back_populates="ports")
    endpoint: Mapped[Endpoint | None] = relationship(
        back_populates="splice_port",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )
