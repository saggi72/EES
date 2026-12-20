"""Harness models (M13-M15 · AU-06..AU-08).

Harness, Branch, Clip, FixingPoint, WireBranchAssignment (M13); Route with
polyline geometry and length (M14); HarnessDrawing and HarnessTable (M15).
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class Harness(Base):
    """A harness (M13 · AU-06)."""

    __tablename__ = "harness"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    branches: Mapped[list[Branch]] = relationship(
        back_populates="harness", cascade="all, delete-orphan", passive_deletes=True
    )


class Branch(Base):
    """A harness branch with clips and fixing points."""

    __tablename__ = "branch"

    id: Mapped[int] = mapped_column(primary_key=True)
    harness_id: Mapped[int] = mapped_column(ForeignKey("harness.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    harness: Mapped[Harness] = relationship(back_populates="branches")
    clips: Mapped[list[Clip]] = relationship(
        back_populates="branch", cascade="all, delete-orphan", passive_deletes=True
    )
    fixing_points: Mapped[list[FixingPoint]] = relationship(
        back_populates="branch", cascade="all, delete-orphan", passive_deletes=True
    )
    routes: Mapped[list[Route]] = relationship(
        back_populates="branch", cascade="all, delete-orphan", passive_deletes=True
    )


class Clip(Base):
    """A clip on a branch."""

    __tablename__ = "clip"

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branch.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    branch: Mapped[Branch] = relationship(back_populates="clips")


class FixingPoint(Base):
    """A fixing point on a branch."""

    __tablename__ = "fixing_point"

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branch.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    branch: Mapped[Branch] = relationship(back_populates="fixing_points")


class WireBranchAssignment(Base):
    """Assigns a wire to a branch (REQ-FR-009)."""

    __tablename__ = "wire_branch_assignment"

    id: Mapped[int] = mapped_column(primary_key=True)
    wire_id: Mapped[int] = mapped_column(ForeignKey("wire.id", ondelete="CASCADE"))
    branch_id: Mapped[int] = mapped_column(ForeignKey("branch.id", ondelete="CASCADE"))


class Route(Base):
    """A 3D route polyline of a branch (M14 · AU-07); points in millimetres."""

    __tablename__ = "route"

    id: Mapped[int] = mapped_column(primary_key=True)
    branch_id: Mapped[int] = mapped_column(ForeignKey("branch.id", ondelete="CASCADE"))
    points: Mapped[str] = mapped_column(String(4000), default="[]")
    length_mm: Mapped[float | None] = mapped_column(Float, default=None)
    branch: Mapped[Branch] = relationship(back_populates="routes")


class HarnessDrawing(Base):
    """A harness drawing linked to a sheet (M15 · AU-08)."""

    __tablename__ = "harness_drawing"

    id: Mapped[int] = mapped_column(primary_key=True)
    harness_id: Mapped[int] = mapped_column(ForeignKey("harness.id", ondelete="CASCADE"))
    sheet_id: Mapped[int] = mapped_column(ForeignKey("sheet.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))


class HarnessTable(Base):
    """A table on a harness drawing (connector or length table)."""

    __tablename__ = "harness_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    harness_drawing_id: Mapped[int] = mapped_column(
        ForeignKey("harness_drawing.id", ondelete="CASCADE")
    )
    table_type: Mapped[str] = mapped_column(String(20), default="CONNECTOR")
    content: Mapped[str] = mapped_column(String(4000), default="[]")
