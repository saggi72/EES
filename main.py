"""MS EES — entry point: launches the topology/schematic editor (UI-1).

Usage:
    .venv\\Scripts\\python.exe main.py            # open the editor (empty project)
    .venv\\Scripts\\python.exe main.py --demo     # open with demo data
    .venv\\Scripts\\python.exe main.py --screenshot out.png   # render and exit
"""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def seed_demo(window: MainWindow) -> None:
    """Place node kinds, an inline connector pair and coloured wires for the demo.

    Coordinates stay inside the A3 frame drawing area (above the title block).
    """
    window.on_drop("ECU", 40.0, 20.0)
    window.on_drop("CONNECTOR", 300.0, 20.0)
    window.on_drop("CONNECTOR", 300.0, 80.0)
    window.on_drop("SPLICE", 170.0, 80.0)
    window.on_drop("FUSE", 40.0, 80.0)
    window.on_drop("MASS", 300.0, 140.0)
    window.on_drop("CROSS_REF", 170.0, 140.0)
    ecu, connector, connector2, splice, fuse, mass, _ = list(window.project.nodes)
    ecu_item = window.node_item(ecu)
    connector_item = window.node_item(connector)
    connector2_item = window.node_item(connector2)
    splice_item = window.node_item(splice)
    fuse_item = window.node_item(fuse)
    mass_item = window.node_item(mass)
    assert ecu_item and connector_item and connector2_item and splice_item and fuse_item
    assert mass_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    pair = window.project.add_connector_pair(
        connector,
        connector2,
        [(connector_item.pins[0].pin_id, connector2_item.pins[0].pin_id)],
        name="B01<->A02",
    )
    window.insert_connector_pair(pair)
    window.create_wire(connector2_item.pins[0], splice_item.pins[0])
    window.create_wire(fuse_item.pins[1], mass_item.pins[0])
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
    """Launch the MS EES editor."""
    app = QApplication(argv)
    window = MainWindow()
    if "--demo" in argv:
        seed_demo(window)
    window.show()
    app.processEvents()
    if "--demo" in argv:
        # fit again after the viewport has its real size (seed_demo ran before show)
        window.canvas.fit()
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
