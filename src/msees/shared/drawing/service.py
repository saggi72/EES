"""SC-06 Drawing service (M06 · WP6.1-WP6.5).

Creates sheets, layers and entities; moves/deletes entities without touching
the Engineering Model (REQ-ENG-002). Geometry is validated per entity type
and stored as JSON in millimetres.
"""

from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from msees.shared.drawing.models import DrawingEntity, Layer, Sheet

ENTITY_TYPES = ("LINE", "POLYLINE", "ARC", "CIRCLE", "TEXT")


class DrawingError(Exception):
    """Raised when a drawing operation violates a rule."""


def _validate_geometry(entity_type: str, geometry: dict[str, Any]) -> None:
    """Validate geometry keys per entity type (millimetres)."""
    required: dict[str, tuple[str, ...]] = {
        "LINE": ("x1", "y1", "x2", "y2"),
        "POLYLINE": ("points",),
        "ARC": ("cx", "cy", "radius", "start_angle", "end_angle"),
        "CIRCLE": ("cx", "cy", "radius"),
        "TEXT": ("x", "y", "text", "height"),
    }
    if entity_type not in required:
        raise DrawingError(f"Unknown entity type: {entity_type}")
    missing = [key for key in required[entity_type] if key not in geometry]
    if missing:
        raise DrawingError(f"{entity_type} missing geometry keys: {', '.join(missing)}")
    if entity_type == "POLYLINE":
        points = geometry["points"]
        if not isinstance(points, list) or len(points) < 2:
            raise DrawingError("POLYLINE requires at least two points")


class DrawingService:
    """Sheet, layer and entity operations."""

    def create_sheet(
        self,
        session: Session,
        project_id: int,
        name: str,
        width_mm: float = 420.0,
        height_mm: float = 297.0,
    ) -> Sheet:
        """Create a sheet with a default layer."""
        sheet = Sheet(project_id=project_id, name=name, width_mm=width_mm, height_mm=height_mm)
        session.add(sheet)
        session.flush()
        self.add_layer(session, sheet, "0")
        return sheet

    def add_layer(
        self,
        session: Session,
        sheet: Sheet,
        name: str,
        color: str = "white",
        visible: bool = True,
        locked: bool = False,
    ) -> Layer:
        """Add a layer to *sheet*."""
        layer = Layer(sheet=sheet, name=name, color=color, visible=visible, locked=locked)
        session.add(layer)
        session.flush()
        return layer

    def add_entity(
        self,
        session: Session,
        sheet: Sheet,
        layer: Layer,
        entity_type: str,
        geometry: dict[str, Any],
        engineering_ref: str | None = None,
    ) -> DrawingEntity:
        """Add a validated entity to *sheet* on *layer*."""
        if layer.locked:
            raise DrawingError(f"Layer {layer.name} is locked")
        _validate_geometry(entity_type, geometry)
        entity = DrawingEntity(
            sheet=sheet,
            layer=layer,
            entity_type=entity_type,
            geometry=json.dumps(geometry),
            engineering_ref=engineering_ref,
        )
        session.add(entity)
        session.flush()
        return entity

    def move_entity(
        self, session: Session, entity: DrawingEntity, dx: float, dy: float
    ) -> DrawingEntity:
        """Translate an entity by (dx, dy) millimetres; connectivity is untouched."""
        geometry = json.loads(entity.geometry)
        if entity.entity_type == "LINE":
            geometry["x1"] += dx
            geometry["y1"] += dy
            geometry["x2"] += dx
            geometry["y2"] += dy
        elif entity.entity_type == "POLYLINE":
            geometry["points"] = [[x + dx, y + dy] for x, y in geometry["points"]]
        elif entity.entity_type in ("ARC", "CIRCLE"):
            geometry["cx"] += dx
            geometry["cy"] += dy
        elif entity.entity_type == "TEXT":
            geometry["x"] += dx
            geometry["y"] += dy
        entity.geometry = json.dumps(geometry)
        session.flush()
        return entity

    def delete_entity(self, session: Session, entity: DrawingEntity) -> None:
        """Delete an entity; the Engineering Model is untouched."""
        session.delete(entity)
        session.flush()

    def list_entities(self, session: Session, sheet: Sheet) -> list[DrawingEntity]:
        """Return entities of *sheet* ordered by id."""
        stmt = (
            select(DrawingEntity)
            .where(DrawingEntity.sheet_id == sheet.id)
            .order_by(DrawingEntity.id)
        )
        return list(session.scalars(stmt))
