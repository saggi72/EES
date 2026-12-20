"""Industrial models (M20-M23 · IN-01..IN-08).

Schematic sheets and cross-references (M20); PLC/IO, terminal strips and
terminal plan (M21); cabinet, enclosure, rail, duct, placed devices and
clearance (M22); 3D placement and collision (M23.1); drilling/cut/label
lists (M23.3).
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class SchematicSheet(Base):
    """An industrial schematic sheet (M20 · IN-01)."""

    __tablename__ = "schematic_sheet"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))


class CrossReference(Base):
    """A cross-reference between schematic sheets (M20)."""

    __tablename__ = "cross_reference"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    from_ref: Mapped[str] = mapped_column(String(100))
    to_ref: Mapped[str] = mapped_column(String(100))


class PlcModule(Base):
    """A PLC module (M21 · IN-02)."""

    __tablename__ = "plc_module"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    channels: Mapped[list[IoChannel]] = relationship(
        back_populates="module", cascade="all, delete-orphan", passive_deletes=True
    )


class IoChannel(Base):
    """An IO channel of a PLC module (REQ-FR-011)."""

    __tablename__ = "io_channel"

    id: Mapped[int] = mapped_column(primary_key=True)
    module_id: Mapped[int] = mapped_column(ForeignKey("plc_module.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(50))
    field_device_ref: Mapped[str | None] = mapped_column(String(100), default=None)
    terminal_ref: Mapped[str | None] = mapped_column(String(100), default=None)
    module: Mapped[PlcModule] = relationship(back_populates="channels")


class FieldDevice(Base):
    """A field device connected to an IO channel (M21)."""

    __tablename__ = "field_device"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))


class TerminalStrip(Base):
    """A terminal strip (M21 · IN-04)."""

    __tablename__ = "terminal_strip"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))


class Jumper(Base):
    """A jumper between two terminals (M21)."""

    __tablename__ = "jumper"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    from_terminal_ref: Mapped[str] = mapped_column(String(100))
    to_terminal_ref: Mapped[str] = mapped_column(String(100))


class TerminalPlanItem(Base):
    """A terminal plan line (REQ-MFG-004)."""

    __tablename__ = "terminal_plan_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    strip_name: Mapped[str] = mapped_column(String(100))
    terminal_name: Mapped[str] = mapped_column(String(100))
    wire_ref: Mapped[str | None] = mapped_column(String(100), default=None)


class Cabinet(Base):
    """A cabinet with enclosure, backplate, rails and ducts (M22 · IN-05)."""

    __tablename__ = "cabinet"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    width_mm: Mapped[float] = mapped_column(Float, default=600.0)
    height_mm: Mapped[float] = mapped_column(Float, default=800.0)
    depth_mm: Mapped[float] = mapped_column(Float, default=250.0)


class Rail(Base):
    """A DIN rail inside a cabinet (M22)."""

    __tablename__ = "rail"

    id: Mapped[int] = mapped_column(primary_key=True)
    cabinet_id: Mapped[int] = mapped_column(ForeignKey("cabinet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    length_mm: Mapped[float] = mapped_column(Float, default=0.0)
    y_mm: Mapped[float] = mapped_column(Float, default=0.0)


class Duct(Base):
    """A cable duct inside a cabinet (M22)."""

    __tablename__ = "duct"

    id: Mapped[int] = mapped_column(primary_key=True)
    cabinet_id: Mapped[int] = mapped_column(ForeignKey("cabinet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    length_mm: Mapped[float] = mapped_column(Float, default=0.0)


class PlacedDevice(Base):
    """A device placed in a cabinet (2D/3D) (M22/M23.1)."""

    __tablename__ = "placed_device"

    id: Mapped[int] = mapped_column(primary_key=True)
    cabinet_id: Mapped[int] = mapped_column(ForeignKey("cabinet.id", ondelete="CASCADE"))
    device_ref: Mapped[str] = mapped_column(String(100))
    x_mm: Mapped[float] = mapped_column(Float, default=0.0)
    y_mm: Mapped[float] = mapped_column(Float, default=0.0)
    z_mm: Mapped[float] = mapped_column(Float, default=0.0)
    width_mm: Mapped[float] = mapped_column(Float, default=0.0)
    height_mm: Mapped[float] = mapped_column(Float, default=0.0)
    depth_mm: Mapped[float] = mapped_column(Float, default=0.0)


class ClearanceResult(Base):
    """A clearance/collision check result (REQ-FR-012)."""

    __tablename__ = "clearance_result"

    id: Mapped[int] = mapped_column(primary_key=True)
    cabinet_id: Mapped[int] = mapped_column(ForeignKey("cabinet.id", ondelete="CASCADE"))
    device_a_ref: Mapped[str] = mapped_column(String(100))
    device_b_ref: Mapped[str] = mapped_column(String(100))
    clearance_mm: Mapped[float] = mapped_column(Float, default=0.0)
    status: Mapped[str] = mapped_column(String(20), default="OK")


class DrillingItem(Base):
    """A drilling plan item (M23.3 · REQ-MFG-005)."""

    __tablename__ = "drilling_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    device_ref: Mapped[str] = mapped_column(String(100))
    x_mm: Mapped[float] = mapped_column(Float, default=0.0)
    y_mm: Mapped[float] = mapped_column(Float, default=0.0)
    diameter_mm: Mapped[float] = mapped_column(Float, default=0.0)


class CutItem(Base):
    """A rail/duct cutting list item (M23.3)."""

    __tablename__ = "cut_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    item_kind: Mapped[str] = mapped_column(String(20), default="RAIL")
    name: Mapped[str] = mapped_column(String(100))
    length_mm: Mapped[float] = mapped_column(Float, default=0.0)


class LabelItem(Base):
    """A label list item (M23.3)."""

    __tablename__ = "label_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    target_ref: Mapped[str] = mapped_column(String(100))
    text: Mapped[str] = mapped_column(String(200))
