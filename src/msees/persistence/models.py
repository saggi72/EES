"""Schema v0 for MS EES project files (M02 · WP2.2).

Ownership note: Project/Settings belong to SC-01, Revision to SC-09. They live
here as the base schema for M02; detailed per-module models arrive in later
phases (M03+).
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


def utc_now() -> datetime:
    """Return the current timezone-aware UTC timestamp."""
    return datetime.now(UTC)


class Project(Base):
    """A single MS EES project (one project file)."""

    __tablename__ = "project"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    settings: Mapped[list[Setting]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class Setting(Base):
    """Project-level key/value setting."""

    __tablename__ = "setting"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    key: Mapped[str] = mapped_column(String(100))
    value: Mapped[str] = mapped_column(Text)
    project: Mapped[Project] = relationship(back_populates="settings")


class Revision(Base):
    """Project revision snapshot (prototype for M02 · WP2.5)."""

    __tablename__ = "revision"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now)
    author: Mapped[str] = mapped_column(String(100))
    note: Mapped[str] = mapped_column(Text, default="")
    snapshot_json: Mapped[str] = mapped_column(Text)
