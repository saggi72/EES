"""UI-1 DXF import/export (CR-001 R3) — schematic <-> DXF via ezdxf.

Export writes the schematic as DXF (mm units): node rectangles and pin dots
on layer NODES, wire polylines on layer WIRES, all texts on layer TEXT.
Import reads LINE/LWPOLYLINE entities on layer WIRES and recreates wires by
snapping the line endpoints to the nearest pins; every other entity is
reported as unsupported (REQ-IMP-006: never guess).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import ezdxf

from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import Endpoint, Project, Wire, new_id
from msees.ui1.scene.geometry import node_size, pin_offset
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.routes import route_midpoint, route_points

LAYER_NODES = "NODES"
LAYER_WIRES = "WIRES"
LAYER_TEXT = "TEXT"
PIN_SNAP_TOLERANCE_MM = 15.0


@dataclass
class DxfImportReport:
    """Result of a DXF import run."""

    total: int = 0
    wires_created: int = 0
    skipped: int = 0
    unsupported: list[str] = field(default_factory=list)


def _endpoint_pos(
    project: Project, layout: LayoutModel, endpoint: Endpoint
) -> tuple[float, float] | None:
    """Return the scene position of an endpoint (node position + pin offset)."""
    node = project.nodes.get(endpoint.node_id)
    if node is None:
        return None
    for index, pin in enumerate(node.pins):
        if pin.id == endpoint.pin_id:
            nx, ny = layout.get(node.id)
            dx, dy = pin_offset(node, index)
            return nx + dx, ny + dy
    return None


def _pin_positions(project: Project, layout: LayoutModel) -> list[tuple[str, str, float, float]]:
    """Return (node_id, pin_id, x, y) for every pin in the project."""
    positions: list[tuple[str, str, float, float]] = []
    for node in project.nodes.values():
        nx, ny = layout.get(node.id)
        for index, pin in enumerate(node.pins):
            dx, dy = pin_offset(node, index)
            positions.append((node.id, pin.id, nx + dx, ny + dy))
    return positions


def _nearest_pin(
    pins: list[tuple[str, str, float, float]], point: tuple[float, float]
) -> tuple[str, str] | None:
    """Return the (node_id, pin_id) nearest to *point* within the tolerance."""
    best: tuple[str, str] | None = None
    best_dist = PIN_SNAP_TOLERANCE_MM
    for node_id, pin_id, x, y in pins:
        dist = ((x - point[0]) ** 2 + (y - point[1]) ** 2) ** 0.5
        if dist <= best_dist:
            best_dist = dist
            best = (node_id, pin_id)
    return best


def export_dxf(
    project: Project,
    layout: LayoutModel,
    wire_bends: dict[str, float],
    path: Path,
) -> Path:
    """Write the schematic to *path* as DXF (R2010, millimetres)."""
    document = ezdxf.new("R2010")  # type: ignore[attr-defined]
    document.header["$INSUNITS"] = 4  # millimetres
    document.layers.add(LAYER_NODES, color=7)
    document.layers.add(LAYER_WIRES, color=3)
    document.layers.add(LAYER_TEXT, color=2)
    modelspace = document.modelspace()
    for node in project.nodes.values():
        x, y = layout.get(node.id)
        width, height = node_size(node)
        modelspace.add_lwpolyline(
            [(x, y), (x + width, y), (x + width, y + height), (x, y + height)],
            close=True,
            dxfattribs={"layer": LAYER_NODES},
        )
        modelspace.add_text(
            f"{node.kind} {node.name}",
            dxfattribs={"layer": LAYER_TEXT, "height": 4.0, "insert": (x + 3, y + 2)},
        )
        for index, pin in enumerate(node.pins):
            dx, dy = pin_offset(node, index)
            modelspace.add_circle((x + dx, y + dy), 1.6, dxfattribs={"layer": LAYER_NODES})
            modelspace.add_text(
                f"{pin.code} {pin.signal_name}".rstrip(),
                dxfattribs={
                    "layer": LAYER_TEXT,
                    "height": 3.0,
                    "insert": (x + 3, y + 10 + index * 7),
                },
            )
    for wire in project.wires.values():
        start = _endpoint_pos(project, layout, wire.endpoint_a)
        end = _endpoint_pos(project, layout, wire.endpoint_b)
        if start is None or end is None:
            continue
        points = route_points(start, end, wire_bends.get(wire.id))
        modelspace.add_lwpolyline(points, dxfattribs={"layer": LAYER_WIRES})
        mid_x, mid_y = route_midpoint(points)
        modelspace.add_text(
            format_wire_label(wire),
            dxfattribs={
                "layer": LAYER_TEXT,
                "height": 3.5,
                "insert": (mid_x + 1, mid_y - 5),
            },
        )
    document.saveas(path)
    return path


def import_dxf(
    path: Path, project: Project, layout: LayoutModel
) -> tuple[list[Wire], DxfImportReport]:
    """Read wires from a DXF file; returns the new wires and a report."""
    document = ezdxf.readfile(path)  # type: ignore[attr-defined]
    modelspace = document.modelspace()
    report = DxfImportReport()
    pins = _pin_positions(project, layout)
    wires: list[Wire] = []
    for entity in modelspace:
        report.total += 1
        entity_type = entity.dxftype()
        layer = entity.dxf.layer
        if layer != LAYER_WIRES:
            report.unsupported.append(f"{entity_type}@{layer}")
            continue
        if entity_type == "LINE":
            start = (entity.dxf.start.x, entity.dxf.start.y)
            end = (entity.dxf.end.x, entity.dxf.end.y)
        elif entity_type == "LWPOLYLINE":
            points = list(entity.get_points())  # type: ignore[attr-defined]
            if len(points) < 2:
                report.skipped += 1
                continue
            start = (points[0][0], points[0][1])
            end = (points[-1][0], points[-1][1])
        else:
            report.unsupported.append(f"{entity_type}@{layer}")
            continue
        pin_a = _nearest_pin(pins, start)
        pin_b = _nearest_pin(pins, end)
        if pin_a is None or pin_b is None or pin_a == pin_b:
            report.skipped += 1
            continue
        wires.append(
            Wire(
                id=new_id(),
                endpoint_a=Endpoint(pin_a[0], pin_a[1]),
                endpoint_b=Endpoint(pin_b[0], pin_b[1]),
            )
        )
        report.wires_created += 1
    return wires, report
