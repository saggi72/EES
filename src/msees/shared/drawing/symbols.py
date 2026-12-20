"""SC-06/SC-13 Symbol & Annotation models (M07 · WP7.1-WP7.5).

Owns SymbolDef (library definition), SymbolInstance (sheet placement linked
to a device), TextStyle and Dimension. Changing a SymbolDef updates every
instance (REQ-FR-014). Symbol library items carry a verification status
(REQ-FR-018): UNVERIFIED by default.
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class SymbolDef(Base):
    """A symbol definition in the symbol library (SC-13)."""

    __tablename__ = "symbol_def"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    category: Mapped[str] = mapped_column(String(50), default="generic")
    geometry: Mapped[str] = mapped_column(String(2000), default="{}")
    verification_status: Mapped[str] = mapped_column(String(20), default="UNVERIFIED")
    instances: Mapped[list[SymbolInstance]] = relationship(
        back_populates="symbol_def", cascade="all, delete-orphan", passive_deletes=True
    )


class SymbolInstance(Base):
    """A placed symbol on a sheet, optionally linked to a device by id."""

    __tablename__ = "symbol_instance"

    id: Mapped[int] = mapped_column(primary_key=True)
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    symbol_def_id: Mapped[int] = mapped_column(ForeignKey("symbol_def.id", ondelete="CASCADE"))
    x: Mapped[float] = mapped_column(Float, default=0.0)
    y: Mapped[float] = mapped_column(Float, default=0.0)
    rotation: Mapped[float] = mapped_column(Float, default=0.0)
    device_ref: Mapped[str | None] = mapped_column(String(100), default=None)
    symbol_def: Mapped[SymbolDef] = relationship(back_populates="instances")


class TextStyle(Base):
    """A text style (font, height) used by TEXT entities and annotations."""

    __tablename__ = "text_style"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    font: Mapped[str] = mapped_column(String(100), default="Arial")
    height_mm: Mapped[float] = mapped_column(Float, default=2.5)


class Dimension(Base):
    """A dimension annotation on a sheet (millimetres)."""

    __tablename__ = "dimension"

    id: Mapped[int] = mapped_column(primary_key=True)
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    x1: Mapped[float] = mapped_column(Float)
    y1: Mapped[float] = mapped_column(Float)
    x2: Mapped[float] = mapped_column(Float)
    y2: Mapped[float] = mapped_column(Float)
    text: Mapped[str | None] = mapped_column(String(100), default=None)
