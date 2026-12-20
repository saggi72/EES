"""SC-02 Device/Component DB models (M03 · WP3.1).

Owns Device and Part records. Library verification status is stored on Part
and managed through SC-13 LibraryService (REQ-FR-018, data level).
"""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base

if TYPE_CHECKING:
    from msees.shared.endpoints.models import Connector


class VerificationStatus(StrEnum):
    """Verification status of a library part (REQ-FR-018)."""

    UNVERIFIED = "UNVERIFIED"
    VERIFIED = "VERIFIED"


class Part(Base):
    """A component/part record (library data)."""

    __tablename__ = "part"

    id: Mapped[int] = mapped_column(primary_key=True)
    part_number: Mapped[str] = mapped_column(String(100), unique=True)
    name: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(50))
    verification_status: Mapped[str] = mapped_column(
        String(20), default=VerificationStatus.UNVERIFIED.value
    )
    source: Mapped[str | None] = mapped_column(String(200), default=None)


class Device(Base):
    """A device/component instance inside a project."""

    __tablename__ = "device"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(200))
    part_id: Mapped[int | None] = mapped_column(
        ForeignKey("part.id", ondelete="SET NULL"), default=None
    )
    part: Mapped[Part | None] = relationship()
    connectors: Mapped[list[Connector]] = relationship(
        "Connector",
        back_populates="device",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
