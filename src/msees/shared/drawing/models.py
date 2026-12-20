"""SC-06 Drawing Engine models (M06 · WP6.1-WP6.5).

Owns Sheet, Layer and DrawingEntity. The Drawing Model references the
Engineering Model by id only (REQ-ENG-001/002): no connectivity semantics
are stored here. Coordinates are millimetres in a right-handed system with
the origin at the sheet's lower-left corner.
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class Sheet(Base):
    """A drawing sheet with a millimetre coordinate system."""

    __tablename__ = "sheet"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    width_mm: Mapped[float] = mapped_column(Float, default=420.0)
    height_mm: Mapped[float] = mapped_column(Float, default=297.0)
    unit: Mapped[str] = mapped_column(String(10), default="mm")
    layers: Mapped[list[Layer]] = relationship(
        back_populates="sheet", cascade="all, delete-orphan", passive_deletes=True
    )
    entities: Mapped[list[DrawingEntity]] = relationship(
        back_populates="sheet", cascade="all, delete-orphan", passive_deletes=True
    )


class Layer(Base):
    """A drawing layer (visibility, lock, colour)."""

    __tablename__ = "layer"

    id: Mapped[int] = mapped_column(primary_key=True)
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    color: Mapped[str] = mapped_column(String(20), default="white")
    visible: Mapped[bool] = mapped_column(default=True)
    locked: Mapped[bool] = mapped_column(default=False)
    sheet: Mapped[Sheet] = relationship(back_populates="layers")


class DrawingEntity(Base):
    """A 2D drawing entity: LINE, POLYLINE, ARC, CIRCLE or TEXT.

    Geometry is stored as JSON in millimetres; ``engineering_ref`` links to
    an engineering object by id string (e.g. ``device:3``) without copying
    connectivity semantics.
    """

    __tablename__ = "drawing_entity"

    id: Mapped[int] = mapped_column(primary_key=True)
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    layer_id: Mapped[int] = mapped_column(ForeignKey("layer.id", ondelete="CASCADE"))
    entity_type: Mapped[str] = mapped_column(String(20))
    geometry: Mapped[str] = mapped_column(String(2000))
    engineering_ref: Mapped[str | None] = mapped_column(String(100), default=None)
    sheet: Mapped[Sheet] = relationship(back_populates="entities")
    layer: Mapped[Layer] = relationship()
