"""UI-1 demo — seeds a project and renders a screenshot.

Run interactively:

    .venv\\Scripts\\python.exe tools\\ui1_demo.py

Render a screenshot (real Windows platform for fonts):

    .venv\\Scripts\\python.exe tools\\ui1_demo.py ^
        --screenshot docs\\reports\\ui1-demo.png
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
sys.path.insert(0, str(REPO_ROOT))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def seed(window: MainWindow) -> None:
    """Place all six node kinds and three wires for the demo."""
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("CONNECTOR", 320.0, 60.0)
    window.on_drop("SPLICE", 200.0, 220.0)
    window.on_drop("FUSE", 40.0, 240.0)
    window.on_drop("MASS", 320.0, 240.0)
    window.on_drop("CROSS_REF", 200.0, 340.0)
    node_ids = list(window.project.nodes)
    ecu, connector, splice, fuse, mass, _ = node_ids
    window.canvas.set_wire_mode(True)
    ecu_item = window.node_item(ecu)
    connector_item = window.node_item(connector)
    splice_item = window.node_item(splice)
    fuse_item = window.node_item(fuse)
    mass_item = window.node_item(mass)
    assert ecu_item and connector_item and splice_item and fuse_item and mass_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(connector_item.pins[1], splice_item.pins[0])
    window.create_wire(fuse_item.pins[1], mass_item.pins[0])
    window.canvas.set_wire_mode(False)
    wire_ids = list(window.project.wires)
    window.edit_wire_field(wire_ids[0], "segment_ref", "912/5")
    window.edit_wire_field(wire_ids[0], "cross_section", "0.35")
    window.edit_wire_field(wire_ids[0], "color", "B")
    window.edit_wire_field(wire_ids[0], "wire_type", "FLRY-A")
    window.edit_wire_field(wire_ids[1], "segment_ref", "912/6")
    window.edit_wire_field(wire_ids[1], "cross_section", "0.5")
    window.edit_wire_field(wire_ids[1], "color", "R")
    window.edit_wire_field(wire_ids[1], "wire_type", "FLRY-B")
    window.edit_wire_field(wire_ids[2], "segment_ref", "912/7")
    window.edit_wire_field(wire_ids[2], "cross_section", "1.0")
    window.edit_wire_field(wire_ids[2], "color", "BK")
    window.edit_wire_field(wire_ids[2], "wire_type", "FLRY-A")
    window.canvas.fit()


def main(argv: list[str]) -> int:
    """Open the editor; with --screenshot <path>, render and exit."""
    app = QApplication(argv)
    window = MainWindow()
    seed(window)
    window.show()
    app.processEvents()
    if "--screenshot" in argv:
        index = argv.index("--screenshot")
        out = Path(argv[index + 1])
        saved = window.grab().save(str(out))
        print(f"screenshot saved: {out} (ok={saved})")
        return 0 if saved else 1
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
