"""SC-06 Controlled drawing update (M08 · WP8.5; REQ-FR-015).

Connectivity changes produce a pending change list for the drawing; layout
changes never change connectivity (REQ-ENG-002). The user approves changes
before they are applied to the Drawing Model.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.connectivity.models import Connection, Net
from msees.shared.drawing.models import DrawingEntity, Sheet


@dataclass(frozen=True)
class PendingChange:
    """A drawing change waiting for approval."""

    change_type: str
    description: str
    connection_id: int


@dataclass
class ControlledUpdateService:
    """Detect connectivity changes that affect a sheet's drawing."""

    approved: list[PendingChange] = field(default_factory=list)

    def pending_changes(self, session: Session, sheet: Sheet) -> list[PendingChange]:
        """Return connections of the sheet's project that have no drawing entity."""
        net_ids = select(Net.id).where(Net.project_id == sheet.project_id)
        connections = session.scalars(
            select(Connection).where(Connection.net_id.in_(net_ids)).order_by(Connection.id)
        ).all()
        drawn_refs = {
            entity.engineering_ref
            for entity in session.scalars(
                select(DrawingEntity).where(DrawingEntity.sheet_id == sheet.id)
            ).all()
            if entity.engineering_ref is not None
        }
        changes: list[PendingChange] = []
        for connection in connections:
            ref = f"connection:{connection.id}"
            if ref not in drawn_refs:
                changes.append(
                    PendingChange(
                        change_type="ADD_CONNECTION",
                        description=f"Connection {connection.id} not drawn on sheet",
                        connection_id=connection.id,
                    )
                )
        return changes

    def approve(self, change: PendingChange) -> None:
        """Mark a change as approved (applied by the drawing editor)."""
        self.approved.append(change)
