"""SC-15 JIG Manager models (CR-001 · REQ-JIG-001..005; M15.JIG).

JigView is a derived view (ADR-018): it references engineering objects by id
and stores layout, never modifying the Engineering Model.
"""

from __future__ import annotations

from sqlalchemy import Float, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from msees.persistence.base import Base


class JigView(Base):
    """A JIG view derived from selected ECUs (REQ-JIG-001)."""

    __tablename__ = "jig_view"

    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(ForeignKey("project.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    revision_id: Mapped[int | None] = mapped_column(
        ForeignKey("revision.id", ondelete="SET NULL"), default=None
    )
    entries: Mapped[list[JigEntry]] = relationship(
        back_populates="jig_view", cascade="all, delete-orphan", passive_deletes=True
    )


class JigEntry(Base):
    """A connector/pin entry in a JIG view (REQ-JIG-001)."""

    __tablename__ = "jig_entry"

    id: Mapped[int] = mapped_column(primary_key=True)
    jig_view_id: Mapped[int] = mapped_column(ForeignKey("jig_view.id", ondelete="CASCADE"))
    ecu_ref: Mapped[str] = mapped_column(String(100))
    connector_ref: Mapped[str] = mapped_column(String(100))
    pin_ref: Mapped[str] = mapped_column(String(100))
    x_mm: Mapped[float] = mapped_column(Float, default=0.0)
    y_mm: Mapped[float] = mapped_column(Float, default=0.0)
    jig_view: Mapped[JigView] = relationship(back_populates="entries")


class JigExternalNet(Base):
    """A net leaving the JIG scope, handled by breakout/load/simulator (REQ-JIG-002)."""

    __tablename__ = "jig_external_net"

    id: Mapped[int] = mapped_column(primary_key=True)
    jig_view_id: Mapped[int] = mapped_column(ForeignKey("jig_view.id", ondelete="CASCADE"))
    net_ref: Mapped[str] = mapped_column(String(100))
    handling: Mapped[str] = mapped_column(String(20), default="BREAKOUT")
    target_ref: Mapped[str | None] = mapped_column(String(100), default=None)
