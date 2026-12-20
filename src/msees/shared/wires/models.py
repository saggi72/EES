"""SC-05 Wire/Cable Engine models (M05 · WP5.1; CR-001 REQ-WIRE-001/002).

Owns WireType, Cable, Core and Wire. A Wire attaches to exactly one
Connection (Plan §13.1: Connection *--0..1 Wire/Core). Missing technical
data is recorded in ``unknown_fields`` (JSON list) instead of being guessed
(REQ-ENG-005).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base

if TYPE_CHECKING:
    from msees.shared.connectivity.models import Connection


class WireType(Base):
    """Catalog entry for a wire type (e.g. FLRY-A); names come from OEM data (OD-022)."""

    __tablename__ = "wire_type"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), unique=True)
    description: Mapped[str | None] = mapped_column(String(200), default=None)


class Cable(Base):
    """A cable with one or more cores."""

    __tablename__ = "cable"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    cable_type: Mapped[str | None] = mapped_column(String(50), default=None)
    cores: Mapped[list[Core]] = relationship(
        back_populates="cable", cascade="all, delete-orphan", passive_deletes=True
    )


class Core(Base):
    """A core of a cable; carries wire-like attributes."""

    __tablename__ = "core"

    id: Mapped[int] = mapped_column(primary_key=True)
    cable_id: Mapped[int] = mapped_column(ForeignKey("cable.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    cross_section_mm2: Mapped[float | None] = mapped_column(Float, default=None)
    color: Mapped[str | None] = mapped_column(String(50), default=None)
    cable: Mapped[Cable] = relationship(back_populates="cores")


class Wire(Base):
    """A wire attached to one connection (REQ-FR-004; CR-001 REQ-WIRE-001)."""

    __tablename__ = "wire"

    id: Mapped[int] = mapped_column(primary_key=True)
    connection_id: Mapped[int | None] = mapped_column(
        ForeignKey("connection.id", ondelete="CASCADE"), unique=True, default=None
    )
    wire_number: Mapped[str] = mapped_column(String(50))
    segment_ref: Mapped[str | None] = mapped_column(String(50), default=None)
    cross_section_mm2: Mapped[float | None] = mapped_column(Float, default=None)
    color: Mapped[str | None] = mapped_column(String(50), default=None)
    wire_type_id: Mapped[int | None] = mapped_column(
        ForeignKey("wire_type.id", ondelete="SET NULL"), default=None
    )
    display_name: Mapped[str] = mapped_column(String(200))
    from_connector: Mapped[str | None] = mapped_column(String(100), default=None)
    to_connector: Mapped[str | None] = mapped_column(String(100), default=None)
    length_mm: Mapped[float | None] = mapped_column(Float, default=None)
    standard: Mapped[str | None] = mapped_column(String(100), default=None)
    unknown_fields: Mapped[str | None] = mapped_column(String(500), default=None)
    connection: Mapped[Connection] = relationship()
    wire_type: Mapped[WireType | None] = relationship()
