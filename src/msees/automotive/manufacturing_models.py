"""Manufacturing models (M16-M18 · AU-09).

ManufacturingItem with engineering reference + revision (traceability),
VerificationRecord (REQ-MFG-006), cut/processing lists (M17), BOM,
instruction and inspection (M18).
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from msees.persistence.base import Base


class ManufacturingItem(Base):
    """A manufacturing item derived from engineering data (M16)."""

    __tablename__ = "manufacturing_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    item_type: Mapped[str] = mapped_column(String(30))
    engineering_ref: Mapped[str] = mapped_column(String(100))
    revision_id: Mapped[int | None] = mapped_column(
        ForeignKey("revision.id", ondelete="SET NULL"), default=None
    )
    verification_status: Mapped[str] = mapped_column(String(20), default="NOT_VERIFIED")


class VerificationRecord(Base):
    """A verification record attached to a revision (REQ-MFG-006, §16.3)."""

    __tablename__ = "verification_record"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    revision_id: Mapped[int | None] = mapped_column(
        ForeignKey("revision.id", ondelete="SET NULL"), default=None
    )
    profile: Mapped[str] = mapped_column(String(100), default="default")
    machine: Mapped[str | None] = mapped_column(String(100), default=None)
    status: Mapped[str] = mapped_column(String(20), default="NOT_VERIFIED")


class CutListItem(Base):
    """A wire cut list item (M17 · REQ-MFG-001)."""

    __tablename__ = "cut_list_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    wire_id: Mapped[int] = mapped_column(ForeignKey("wire.id", ondelete="CASCADE"))
    length_mm: Mapped[float | None] = mapped_column(Float, default=None)
    quantity: Mapped[int] = mapped_column(default=1)


class ProcessingItem(Base):
    """A wire processing item: strip, seal or crimp (M17)."""

    __tablename__ = "processing_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    wire_id: Mapped[int] = mapped_column(ForeignKey("wire.id", ondelete="CASCADE"))
    process_type: Mapped[str] = mapped_column(String(20))
    end: Mapped[str] = mapped_column(String(10), default="A")
    value_mm: Mapped[float | None] = mapped_column(Float, default=None)


class BomItem(Base):
    """A BOM line grouped by part number (M18 · REQ-FR-017)."""

    __tablename__ = "bom_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    part_number: Mapped[str] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(String(200), default=None)
    quantity: Mapped[int] = mapped_column(default=1)


class Instruction(Base):
    """An assembly instruction step (M18)."""

    __tablename__ = "instruction"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    step_number: Mapped[int] = mapped_column(default=1)
    text: Mapped[str] = mapped_column(String(1000))


class InspectionItem(Base):
    """An inspection checklist item (M18)."""

    __tablename__ = "inspection_item"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    check_text: Mapped[str] = mapped_column(String(500))
    result: Mapped[str] = mapped_column(String(20), default="NOT_VERIFIED")
