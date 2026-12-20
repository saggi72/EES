"""UI-1 Excel import/export (M09.1 · CR-001 R2) — pin and wire tables.

Export writes two sheets: "Pins" (node, kind, pin code, signal) and "Wires"
(label, from, to, segment, cross-section, colour, type, length). Import
rebuilds a project from those sheets; endpoints are resolved from the
"Node.Pin" labels, unknown rows are skipped (never guessed).
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook, load_workbook

from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import (
    NODE_KINDS,
    Endpoint,
    Pin,
    Project,
    new_id,
)
from msees.ui1.scene.layout import LayoutModel
from msees.ui1.scene.routes import route_points, wire_length

PIN_HEADERS = ["Nút", "Loại", "Mã pin", "Tín hiệu"]
WIRE_HEADERS = [
    "Nhãn",
    "Từ",
    "Tới",
    "Số đoạn",
    "Tiết diện",
    "Màu",
    "Loại dây",
    "Dài (mm)",
]


def _wire_length(project: Project, layout: LayoutModel, wire_id: str) -> float:
    """Return the routed length of a wire in millimetres."""
    wire = project.wires[wire_id]
    node_a = project.nodes.get(wire.endpoint_a.node_id)
    node_b = project.nodes.get(wire.endpoint_b.node_id)
    if node_a is None or node_b is None:
        return 0.0
    from msees.ui1.scene.geometry import pin_offset

    index_a = next(
        (i for i, pin in enumerate(node_a.pins) if pin.id == wire.endpoint_a.pin_id),
        0,
    )
    index_b = next(
        (i for i, pin in enumerate(node_b.pins) if pin.id == wire.endpoint_b.pin_id),
        0,
    )
    ax, ay = layout.get(node_a.id)
    bx, by = layout.get(node_b.id)
    dx_a, dy_a = pin_offset(node_a, index_a)
    dx_b, dy_b = pin_offset(node_b, index_b)
    points = route_points((ax + dx_a, ay + dy_a), (bx + dx_b, by + dy_b))
    return wire_length(points)


def export_xlsx(
    project: Project,
    layout: LayoutModel,
    path: Path,
) -> Path:
    """Write the pin and wire tables to *path* as XLSX."""
    workbook = Workbook()
    pins_sheet = workbook.active
    assert pins_sheet is not None
    pins_sheet.title = "Pins"
    pins_sheet.append(PIN_HEADERS)
    for node in project.nodes.values():
        for pin in node.pins:
            pins_sheet.append([node.name, node.kind, pin.code, pin.signal_name])
    wires_sheet = workbook.create_sheet("Wires")
    wires_sheet.append(WIRE_HEADERS)
    for wire in project.wires.values():
        wires_sheet.append(
            [
                format_wire_label(wire),
                project.endpoint_label(wire.endpoint_a),
                project.endpoint_label(wire.endpoint_b),
                wire.segment_ref,
                wire.cross_section,
                wire.color,
                wire.wire_type,
                round(_wire_length(project, layout, wire.id), 1),
            ]
        )
    workbook.save(path)
    return path


def _resolve_endpoint(project: Project, label: str) -> Endpoint | None:
    """Resolve a ``Node.Pin`` label to an endpoint (None when unknown)."""
    if not label or "." not in label:
        return None
    node_name, pin_code = label.rsplit(".", 1)
    for node in project.nodes.values():
        if node.name != node_name:
            continue
        for pin in node.pins:
            if pin.code == pin_code:
                return Endpoint(node.id, pin.id)
    return None


def import_xlsx(path: Path) -> tuple[Project, LayoutModel]:
    """Rebuild a project and its layout from an XLSX file."""
    workbook = load_workbook(path, read_only=True)
    project = Project()
    layout = LayoutModel()
    node_by_name: dict[str, str] = {}
    if "Pins" in workbook.sheetnames:
        pins_sheet = workbook["Pins"]
        for row in pins_sheet.iter_rows(min_row=2, values_only=True):
            if not row or not row[0]:
                continue
            name = str(row[0])
            kind = str(row[1]) if row[1] else "CONNECTOR"
            if kind not in NODE_KINDS:
                kind = "CONNECTOR"
            code = str(row[2]) if row[2] else ""
            signal = str(row[3]) if row[3] else ""
            if name not in node_by_name:
                node = project.add_node(kind, name=name, pins=[])
                node_by_name[name] = node.id
                index = len(node_by_name) - 1
                layout.set(
                    node.id,
                    40.0 + (index % 4) * 260.0,
                    40.0 + (index // 4) * 200.0,
                )
            node = project.nodes[node_by_name[name]]
            node.pins.append(Pin(id=new_id(), code=code, signal_name=signal))
    if "Wires" in workbook.sheetnames:
        wires_sheet = workbook["Wires"]
        for row in wires_sheet.iter_rows(min_row=2, values_only=True):
            if not row or not row[1] or not row[2]:
                continue
            endpoint_a = _resolve_endpoint(project, str(row[1]))
            endpoint_b = _resolve_endpoint(project, str(row[2]))
            if endpoint_a is None or endpoint_b is None:
                continue
            project.add_wire(
                endpoint_a,
                endpoint_b,
                segment_ref=str(row[3]) if row[3] else "",
                cross_section=str(row[4]) if row[4] else "",
                color=str(row[5]) if row[5] else "",
                wire_type=str(row[6]) if row[6] else "",
            )
    return project, layout
