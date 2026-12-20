"""SC-05 Wire/Cable service (M05 · WP5.1-WP5.4; CR-001 REQ-WIRE-001/002/004).

Creates wire types, cables, cores and wires; enforces one wire per
connection and records missing data as UNKNOWN instead of guessing.
"""

from __future__ import annotations

import json
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.connectivity.models import Connection, Net
from msees.shared.wires.models import Cable, Core, Wire, WireType


class WireError(Exception):
    """Raised when a wire operation violates a rule."""


def parse_segment_ref(ref: str) -> tuple[int, int]:
    """Parse a segment reference like ``912/5`` into (wire_number, segment_number).

    Interpretation follows assumption AS-07; the exact meaning of the part
    after ``/`` is OD-021 (TBD) and may be reconfigured.
    """
    wire_part, sep, segment_part = ref.partition("/")
    if not sep or not wire_part.isdigit() or not segment_part.isdigit():
        raise ValueError(f"Invalid segment reference: {ref!r} (expected '<number>/<number>')")
    return int(wire_part), int(segment_part)


class WireService:
    """Wire type, cable, core and wire operations."""

    def create_wire_type(
        self, session: Session, name: str, description: str | None = None
    ) -> WireType:
        """Create a wire type catalog entry."""
        wire_type = WireType(name=name, description=description)
        session.add(wire_type)
        session.flush()
        return wire_type

    def create_cable(
        self, session: Session, project_id: int, name: str, cable_type: str | None = None
    ) -> Cable:
        """Create a cable in *project_id*."""
        cable = Cable(project_id=project_id, name=name, cable_type=cable_type)
        session.add(cable)
        session.flush()
        return cable

    def add_core(
        self,
        session: Session,
        cable: Cable,
        name: str,
        cross_section_mm2: float | None = None,
        color: str | None = None,
    ) -> Core:
        """Add a core to *cable*."""
        core = Core(cable=cable, name=name, cross_section_mm2=cross_section_mm2, color=color)
        session.add(core)
        session.flush()
        return core

    def create_wire(
        self,
        session: Session,
        *,
        connection: Connection,
        wire_number: str,
        display_name: str,
        segment_ref: str | None = None,
        cross_section_mm2: float | None = None,
        color: str | None = None,
        wire_type: WireType | None = None,
        from_connector: str | None = None,
        to_connector: str | None = None,
        length_mm: float | None = None,
        standard: str | None = None,
        unknown_fields: Sequence[str] | None = None,
    ) -> Wire:
        """Create a wire on *connection* (one wire per connection)."""
        if connection.id is None:
            raise WireError("Wire requires a persisted connection")
        existing = session.scalar(select(Wire).where(Wire.connection_id == connection.id))
        if existing is not None:
            raise WireError(f"Connection {connection.id} already has wire {existing.id}")
        if segment_ref is not None:
            parse_segment_ref(segment_ref)  # validate format early
        wire = Wire(
            connection_id=connection.id,
            wire_number=wire_number,
            display_name=display_name,
            segment_ref=segment_ref,
            cross_section_mm2=cross_section_mm2,
            color=color,
            wire_type=wire_type,
            from_connector=from_connector,
            to_connector=to_connector,
            length_mm=length_mm,
            standard=standard,
            unknown_fields=json.dumps(list(unknown_fields)) if unknown_fields else None,
        )
        session.add(wire)
        session.flush()
        return wire

    def list_wires(self, session: Session, project_id: int) -> list[Wire]:
        """Return wires of *project_id* (including imported wires not yet linked)."""
        stmt = (
            select(Wire)
            .outerjoin(Connection, Wire.connection_id == Connection.id)
            .outerjoin(Net, Connection.net_id == Net.id)
            .where((Net.project_id == project_id) | (Wire.connection_id.is_(None)))
            .order_by(Wire.id)
        )
        return list(session.scalars(stmt))
