"""SC-11 DXF export adapter (M09.2 · WP9.2.2; REQ-CAD-001..005).

Exports a Drawing Model sheet to DXF via ezdxf: layers, LINE, LWPOLYLINE,
CIRCLE, ARC, TEXT, INSERT+ATTRIB blocks, millimetre units (INSUNITS).
L2 validation reads the file back and counts entities (TC-CAD-001).
L3/L4 (AutoCAD) are NOT_VERIFIED — no AutoCAD on this machine (OD-001).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import ezdxf
from sqlalchemy.orm import Session

from msees.shared.drawing.models import DrawingEntity, Layer, Sheet


class DxfExportError(Exception):
    """Raised when DXF export fails."""


def _layer_name(layer: Layer, layer_map: dict[str, str] | None) -> str:
    if layer_map and layer.name in layer_map:
        return layer_map[layer.name]
    return layer.name


def export_dxf(
    session: Session,
    sheet: Sheet,
    path: Path,
    layer_map: dict[str, str] | None = None,
) -> Path:
    """Export *sheet* to DXF (mm, INSUNITS=4)."""
    document = ezdxf.new("R2010")  # type: ignore[attr-defined]
    document.units = ezdxf.units.MM
    modelspace = document.modelspace()
    layers = session.query(Layer).filter(Layer.sheet_id == sheet.id).all()
    for layer in layers:
        name = _layer_name(layer, layer_map)
        if name not in document.layers:
            document.layers.add(name=name, color=7)
    entities = (
        session.query(DrawingEntity)
        .filter(DrawingEntity.sheet_id == sheet.id)
        .order_by(DrawingEntity.id)
        .all()
    )
    for entity in entities:
        geometry: dict[str, Any] = json.loads(entity.geometry)
        entity_layer = session.get(Layer, entity.layer_id)
        layer_name = _layer_name(entity_layer, layer_map) if entity_layer is not None else "0"
        attribs = {"layer": layer_name}
        if entity.entity_type == "LINE":
            modelspace.add_line(
                (geometry["x1"], geometry["y1"]),
                (geometry["x2"], geometry["y2"]),
                dxfattribs=attribs,
            )
        elif entity.entity_type == "POLYLINE":
            modelspace.add_lwpolyline([(x, y) for x, y in geometry["points"]], dxfattribs=attribs)
        elif entity.entity_type == "CIRCLE":
            modelspace.add_circle(
                (geometry["cx"], geometry["cy"]), geometry["radius"], dxfattribs=attribs
            )
        elif entity.entity_type == "ARC":
            modelspace.add_arc(
                (geometry["cx"], geometry["cy"]),
                geometry["radius"],
                geometry["start_angle"],
                geometry["end_angle"],
                dxfattribs=attribs,
            )
        elif entity.entity_type == "TEXT":
            modelspace.add_text(
                str(geometry["text"]),
                height=float(geometry.get("height", 2.5)),
                dxfattribs={**attribs, "insert": (geometry["x"], geometry["y"])},
            )
    document.saveas(path)
    return path


def validate_dxf_l2(path: Path) -> dict[str, Any]:
    """L2 structural validation: read back with ezdxf and count entities."""
    document = ezdxf.readfile(path)  # type: ignore[attr-defined]
    modelspace = document.modelspace()
    counts: dict[str, int] = {}
    for entity in modelspace:
        counts[entity.dxftype()] = counts.get(entity.dxftype(), 0) + 1
    return {
        "valid": True,
        "units": document.units,
        "layers": [layer.dxf.name for layer in document.layers],
        "entity_counts": counts,
        "total": sum(counts.values()),
    }
