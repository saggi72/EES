"""SC-10 DXF import adapter (CR-001 · REQ-CADIMP-001..003; M09.1.DXF).

Imports DXF entities (LINE, LWPOLYLINE, CIRCLE, ARC, TEXT) into the Drawing
Model with declared layer mapping. Entities outside the mapping are reported
as unsupported, never guessed (REQ-CADIMP-003). Import Report follows
REQ-IMP-007: total = success + skipped + errors.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import ezdxf
from sqlalchemy.orm import Session

from msees.shared.drawing.models import Sheet
from msees.shared.drawing.service import DrawingService


@dataclass
class DxfImportReport:
    """DXF import result (REQ-CADIMP-002)."""

    total: int = 0
    success: int = 0
    skipped: int = 0
    unsupported: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    def summary(self) -> str:
        """Return a one-line summary."""
        return (
            f"total={self.total} success={self.success} skipped={self.skipped} "
            f"unsupported={len(self.unsupported)} errors={len(self.errors)}"
        )


def _entity_geometry(entity: Any) -> dict[str, Any] | None:
    """Convert a DXF entity to Drawing Model geometry, or None if unsupported."""
    entity_type = entity.dxftype()
    if entity_type == "LINE":
        start = entity.dxf.start
        end = entity.dxf.end
        return {"x1": start.x, "y1": start.y, "x2": end.x, "y2": end.y}
    if entity_type == "LWPOLYLINE":
        points = [[point[0], point[1]] for point in entity.get_points()]
        return {"points": points}
    if entity_type == "CIRCLE":
        center = entity.dxf.center
        return {"cx": center.x, "cy": center.y, "radius": entity.dxf.radius}
    if entity_type == "ARC":
        center = entity.dxf.center
        return {
            "cx": center.x,
            "cy": center.y,
            "radius": entity.dxf.radius,
            "start_angle": entity.dxf.start_angle,
            "end_angle": entity.dxf.end_angle,
        }
    if entity_type == "TEXT":
        insert = entity.dxf.insert
        return {
            "x": insert.x,
            "y": insert.y,
            "text": entity.dxf.text,
            "height": entity.dxf.height,
        }
    return None


def import_dxf(
    session: Session,
    sheet: Sheet,
    path: Path,
    layer_map: dict[str, str] | None = None,
) -> DxfImportReport:
    """Import DXF entities into *sheet* using *layer_map* (DXF layer -> MS EES layer)."""
    report = DxfImportReport()
    document = ezdxf.readfile(path)  # type: ignore[attr-defined]
    modelspace = document.modelspace()
    drawing = DrawingService()
    existing_layers = {layer.name: layer for layer in sheet.layers}
    for entity in modelspace:
        report.total += 1
        dxf_layer = entity.dxf.get("layer", "0")
        target_layer_name = layer_map.get(dxf_layer) if layer_map else dxf_layer
        if target_layer_name is None:
            report.unsupported.append(f"{entity.dxftype()} on layer {dxf_layer}")
            report.skipped += 1
            continue
        geometry = _entity_geometry(entity)
        if geometry is None:
            report.unsupported.append(f"{entity.dxftype()} (entity type)")
            report.skipped += 1
            continue
        layer = existing_layers.get(target_layer_name)
        if layer is None:
            layer = drawing.add_layer(session, sheet, target_layer_name)
            existing_layers[target_layer_name] = layer
        drawing.add_entity(
            session,
            sheet,
            layer,
            entity.dxftype(),
            geometry,
            engineering_ref=f"dxf:{entity.dxf.handle}",
        )
        report.success += 1
    session.flush()
    return report
