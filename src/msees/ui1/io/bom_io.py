"""UI-1 BOM export (EPLAN-style) — connector list, wire list and summary.

Three XLSX sheets: Connectors (name, kind, pin count, signals), Wires
(label, from, to, cross-section, colour, type) and Summary (counts).
"""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook

from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import Project


def export_bom(project: Project, path: Path) -> Path:
    """Write the BOM to *path* as XLSX."""
    workbook = Workbook()
    connectors = workbook.active
    assert connectors is not None
    connectors.title = "Connectors"
    connectors.append(["Connector", "Loại", "Số pin", "Tín hiệu"])
    for node in project.nodes.values():
        signals = ", ".join(pin.signal_name for pin in node.pins if pin.signal_name)
        connectors.append([node.name, node.kind, len(node.pins), signals])
    wires = workbook.create_sheet("Wires")
    wires.append(["Nhãn", "Từ", "Tới", "Tiết diện", "Màu", "Loại dây"])
    for wire in project.wires.values():
        wires.append(
            [
                format_wire_label(wire),
                project.endpoint_label(wire.endpoint_a),
                project.endpoint_label(wire.endpoint_b),
                wire.cross_section,
                wire.color,
                wire.wire_type,
            ]
        )
    summary = workbook.create_sheet("Summary")
    summary.append(["Hạng mục", "Số lượng"])
    summary.append(["Nút", len(project.nodes)])
    summary.append(["Dây", len(project.wires)])
    summary.append(["Pin", sum(len(node.pins) for node in project.nodes.values())])
    workbook.save(path)
    return path
