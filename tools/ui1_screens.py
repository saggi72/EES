"""Render screenshots of all five mockup screens (UI-1).

Outputs to docs/reports/:
    ui1-screen-editor.png       — Editor view
    ui1-screen-newproject.png   — Tạo dự án mới
    ui1-screen-jigdialog.png    — Chọn ECU cho JIG
    ui1-screen-jig.png          — JIG layout
    ui1-screen-files.png        — Quản lý dự án và tệp

Run: .venv\\Scripts\\python.exe tools/ui1_screens.py
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.domain.files import (  # noqa: E402
    ROLE_EXPORT,
    ROLE_IMPORT,
    ROLE_IMPORT_CAD,
    ROLE_SCHEMATIC,
    FileRegistry,
)
from msees.ui1.domain.jig import derive_jig  # noqa: E402
from msees.ui1.ui.files_window import FilesWindow  # noqa: E402
from msees.ui1.ui.jig_dialog import JigDialog  # noqa: E402
from msees.ui1.ui.jig_window import JigWindow  # noqa: E402
from msees.ui1.ui.new_project_dialog import NewProjectDialog  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402

OUT_DIR = REPO_ROOT / "docs" / "reports"


def seed_editor(window: MainWindow) -> None:
    """Seed the editor with the mockup-like schematic (ECU + X1 + wires)."""
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("CONNECTOR", 340.0, 60.0)
    window.on_drop("FUSE", 40.0, 260.0)
    window.on_drop("MASS", 340.0, 260.0)
    ecu, connector, fuse, mass = list(window.project.nodes)
    ecu_item = window.node_item(ecu)
    connector_item = window.node_item(connector)
    fuse_item = window.node_item(fuse)
    mass_item = window.node_item(mass)
    assert ecu_item and connector_item and fuse_item and mass_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(ecu_item.pins[1], connector_item.pins[1])
    window.create_wire(fuse_item.pins[1], mass_item.pins[0])
    wire_ids = list(window.project.wires)
    for wire_id, (segment, section, colour, wire_type) in zip(
        wire_ids,
        (
            ("912/5", "0.35", "B", "FLRY-A"),
            ("912/6", "0.5", "R", "FLRY-B"),
            ("912/7", "1.0", "BK", "FLRY-A"),
        ),
        strict=False,
    ):
        window.edit_wire_field(wire_id, "segment_ref", segment)
        window.edit_wire_field(wire_id, "cross_section", section)
        window.edit_wire_field(wire_id, "color", colour)
        window.edit_wire_field(wire_id, "wire_type", wire_type)
    window.canvas.fit()


def seed_jig_editor(window: MainWindow) -> None:
    """Seed two ECUs + power + external connector for the JIG screens."""
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("ECU", 340.0, 60.0)
    window.on_drop("FUSE", 40.0, 260.0)
    window.on_drop("MASS", 340.0, 260.0)
    window.on_drop("CONNECTOR", 640.0, 60.0)
    ecu_a, ecu_b, fuse, mass, connector = list(window.project.nodes)
    ecu_a_item = window.node_item(ecu_a)
    ecu_b_item = window.node_item(ecu_b)
    fuse_item = window.node_item(fuse)
    mass_item = window.node_item(mass)
    connector_item = window.node_item(connector)
    assert ecu_a_item and ecu_b_item and fuse_item and mass_item and connector_item
    window.create_wire(ecu_a_item.pins[0], ecu_b_item.pins[0])
    window.create_wire(fuse_item.pins[1], ecu_a_item.pins[1])
    window.create_wire(ecu_b_item.pins[1], mass_item.pins[0])
    window.create_wire(ecu_a_item.pins[2], connector_item.pins[0])
    window.canvas.fit()


def main() -> int:
    """Render all five screens."""
    app = QApplication(sys.argv)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    editor = MainWindow()
    seed_editor(editor)
    editor.show()
    app.processEvents()
    editor.grab().save(str(OUT_DIR / "ui1-screen-editor.png"))
    print("editor saved")
    new_project = NewProjectDialog(editor)
    new_project.show()
    app.processEvents()
    new_project.grab().save(str(OUT_DIR / "ui1-screen-newproject.png"))
    print("new project saved")
    new_project.close()
    jig_editor = MainWindow()
    seed_jig_editor(jig_editor)
    jig_editor.show()
    app.processEvents()
    jig_dialog = JigDialog(jig_editor)
    jig_dialog.show()
    app.processEvents()
    jig_dialog.grab().save(str(OUT_DIR / "ui1-screen-jigdialog.png"))
    print("jig dialog saved")
    jig_dialog.close()
    ecu_ids = [nid for nid, node in jig_editor.project.nodes.items() if node.kind == "ECU"]
    result = derive_jig(jig_editor.project, jig_editor.layout_model, ecu_ids)
    jig_window = JigWindow("JIG_SGC_MHU", result)
    jig_window.show()
    app.processEvents()
    jig_window.grab().save(str(OUT_DIR / "ui1-screen-jig.png"))
    print("jig window saved")
    registry = FileRegistry("Project_Moi")
    registry.add("Sheet-01", ROLE_SCHEMATIC, ".msees")
    registry.add("pin_define.xlsx", ROLE_IMPORT, "Excel")
    registry.add("topology.dxf", ROLE_IMPORT_CAD, "DXF")
    registry.add("wire_list.xlsx", ROLE_EXPORT, "Excel")
    registry.add("netlist.json", ROLE_EXPORT, "JSON")
    files_window = FilesWindow(registry)
    files_window.show()
    app.processEvents()
    files_window.grab().save(str(OUT_DIR / "ui1-screen-files.png"))
    print("files window saved")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
