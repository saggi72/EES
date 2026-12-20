"""Automotive core models (M10-M12 · AU-01..AU-05).

ECU, pin assignment (M10); power source, power net, fuse, relay (M11);
bus, network node, gateway (M12). All reference the Engineering Model by id.
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class Ecu(Base):
    """An ECU (M10 · AU-02)."""

    __tablename__ = "ecu"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    device_id: Mapped[int | None] = mapped_column(
        ForeignKey("device.id", ondelete="SET NULL"), default=None
    )
    assignments: Mapped[list[EcuPinAssignment]] = relationship(
        back_populates="ecu", cascade="all, delete-orphan", passive_deletes=True
    )


class EcuPinAssignment(Base):
    """A signal assigned to an ECU pin (REQ-FR-007)."""

    __tablename__ = "ecu_pin_assignment"

    id: Mapped[int] = mapped_column(primary_key=True)
    ecu_id: Mapped[int] = mapped_column(ForeignKey("ecu.id", ondelete="CASCADE"))
    pin_ref: Mapped[str] = mapped_column(String(100))
    signal_name: Mapped[str] = mapped_column(String(100))
    ecu: Mapped[Ecu] = relationship(back_populates="assignments")


class PowerSource(Base):
    """A power source (battery, KL30/KL15/ACC/KL31 rails) (M11 · AU-03)."""

    __tablename__ = "power_source"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    voltage_class: Mapped[str] = mapped_column(String(10), default="LV")


class PowerNet(Base):
    """A power net with an LV/HV voltage class (REQ-ENG-008)."""

    __tablename__ = "power_net"

    id: Mapped[int] = mapped_column(primary_key=True)
    net_id: Mapped[int] = mapped_column(ForeignKey("net.id", ondelete="CASCADE"))
    voltage_class: Mapped[str] = mapped_column(String(10), default="LV")
    voltage_v: Mapped[float | None] = mapped_column(Float, default=None)


class Fuse(Base):
    """A fuse with in/out terminals (REQ-FR-006)."""

    __tablename__ = "fuse"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    rating_a: Mapped[float | None] = mapped_column(Float, default=None)
    terminal_in_ref: Mapped[str | None] = mapped_column(String(100), default=None)
    terminal_out_ref: Mapped[str | None] = mapped_column(String(100), default=None)


class Relay(Base):
    """A relay with coil and contact terminals (M11 · AU-04)."""

    __tablename__ = "relay"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    coil_terminal_ref: Mapped[str | None] = mapped_column(String(100), default=None)


class Bus(Base):
    """A network bus: CAN, LIN or Automotive Ethernet (M12 · AU-05)."""

    __tablename__ = "bus"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    bus_type: Mapped[str] = mapped_column(String(10), default="CAN")
    nodes: Mapped[list[NetworkNode]] = relationship(
        back_populates="bus", cascade="all, delete-orphan", passive_deletes=True
    )


class NetworkNode(Base):
    """A node on a bus, optionally linked to an ECU."""

    __tablename__ = "network_node"

    id: Mapped[int] = mapped_column(primary_key=True)
    bus_id: Mapped[int] = mapped_column(ForeignKey("bus.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    ecu_id: Mapped[int | None] = mapped_column(
        ForeignKey("ecu.id", ondelete="SET NULL"), default=None
    )
    bus: Mapped[Bus] = relationship(back_populates="nodes")


class Gateway(Base):
    """A gateway between two buses."""

    __tablename__ = "gateway"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    bus_a_id: Mapped[int | None] = mapped_column(
        ForeignKey("bus.id", ondelete="SET NULL"), default=None
    )
    bus_b_id: Mapped[int | None] = mapped_column(
        ForeignKey("bus.id", ondelete="SET NULL"), default=None
    )
