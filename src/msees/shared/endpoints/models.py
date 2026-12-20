"""SC-03 Connector/Terminal/Pin Model (M03 · WP3.2, WP3.3; M04 splice port).

Owns Connector, Terminal, Pin and the Endpoint identity table. Endpoints get
system-assigned stable ids; display_name is only an attribute (Plan §13.3).
"""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base

if TYPE_CHECKING:
    from msees.shared.connectivity.models import SplicePort
    from msees.shared.devices.models import Device, Part

ENDPOINT_KIND_CHECK = (
    "(kind = 'PIN' AND pin_id IS NOT NULL AND terminal_id IS NULL "
    "AND connector_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'TERMINAL' AND terminal_id IS NOT NULL AND pin_id IS NULL "
    "AND connector_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'CONNECTOR' AND connector_id IS NOT NULL AND pin_id IS NULL "
    "AND terminal_id IS NULL AND splice_port_id IS NULL) OR "
    "(kind = 'SPLICE_PORT' AND splice_port_id IS NOT NULL AND pin_id IS NULL "
    "AND terminal_id IS NULL AND connector_id IS NULL)"
)


class EndpointKind(StrEnum):
    """Endpoint kinds (SplicePort added in M04)."""

    PIN = "PIN"
    TERMINAL = "TERMINAL"
    CONNECTOR = "CONNECTOR"
    SPLICE_PORT = "SPLICE_PORT"


class Connector(Base):
    """A connector belonging to a device."""

    __tablename__ = "connector"

    id: Mapped[int] = mapped_column(primary_key=True)
    device_id: Mapped[int] = mapped_column(ForeignKey("device.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    part_id: Mapped[int | None] = mapped_column(
        ForeignKey("part.id", ondelete="SET NULL"), default=None
    )
    part: Mapped[Part | None] = relationship("Part")
    device: Mapped[Device] = relationship("Device", back_populates="connectors")
    pins: Mapped[list[Pin]] = relationship(
        back_populates="connector", cascade="all, delete-orphan", passive_deletes=True
    )
    terminals: Mapped[list[Terminal]] = relationship(
        back_populates="connector", cascade="all, delete-orphan", passive_deletes=True
    )


class Terminal(Base):
    """A terminal inside a connector (terminal strips, fuse/relay terminals)."""

    __tablename__ = "terminal"

    id: Mapped[int] = mapped_column(primary_key=True)
    connector_id: Mapped[int] = mapped_column(ForeignKey("connector.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    position: Mapped[int | None] = mapped_column(default=None)
    connector: Mapped[Connector] = relationship(back_populates="terminals")
    endpoint: Mapped[Endpoint | None] = relationship(
        back_populates="terminal",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )


class Pin(Base):
    """A pin inside a connector."""

    __tablename__ = "pin"

    id: Mapped[int] = mapped_column(primary_key=True)
    connector_id: Mapped[int] = mapped_column(ForeignKey("connector.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    position: Mapped[int | None] = mapped_column(default=None)
    connector: Mapped[Connector] = relationship(back_populates="pins")
    endpoint: Mapped[Endpoint | None] = relationship(
        back_populates="pin",
        cascade="all, delete-orphan",
        passive_deletes=True,
        uselist=False,
    )


class Endpoint(Base):
    """Stable endpoint identity referencing exactly one Pin, Terminal, Connector or SplicePort."""

    __tablename__ = "endpoint"
    __table_args__ = (CheckConstraint(ENDPOINT_KIND_CHECK, name="kind_consistent"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(20))
    pin_id: Mapped[int | None] = mapped_column(
        ForeignKey("pin.id", ondelete="CASCADE"), unique=True, default=None
    )
    terminal_id: Mapped[int | None] = mapped_column(
        ForeignKey("terminal.id", ondelete="CASCADE"), unique=True, default=None
    )
    connector_id: Mapped[int | None] = mapped_column(
        ForeignKey("connector.id", ondelete="CASCADE"), unique=True, default=None
    )
    splice_port_id: Mapped[int | None] = mapped_column(
        ForeignKey("splice_port.id", ondelete="CASCADE"), unique=True, default=None
    )
    display_name: Mapped[str] = mapped_column(String(200))
    pin: Mapped[Pin | None] = relationship(back_populates="endpoint")
    terminal: Mapped[Terminal | None] = relationship(back_populates="endpoint")
    splice_port: Mapped[SplicePort | None] = relationship(back_populates="endpoint")
