"""Night session F-E evidence — auto-layout applied to a messy scene."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    """Drop nodes at messy positions, pin one, auto-layout and save a screenshot."""
    app = QApplication(argv)
    window = MainWindow()
    window.on_drop("ECU", 420.0, 300.0)
    window.on_drop("ECU", 120.0, 80.0)
    window.on_drop("CONNECTOR", 600.0, 500.0)
    window.on_drop("CONNECTOR", 30.0, 420.0)
    window.on_drop("SPLICE", 300.0, 150.0)
    window.on_drop("FUSE", 500.0, 60.0)
    window.on_drop("MASS", 200.0, 520.0)
    window.on_drop("BATTERY", 650.0, 200.0)
    ids = list(window.project.nodes)
    ecu_a, ecu_b, connector_a, connector_b, splice, fuse, mass, battery = ids
    items = {}
    for node_id in ids:
        item = window.node_item(node_id)
        assert item is not None
        items[node_id] = item
    window.create_wire(items[battery].pins[0], items[fuse].pins[0])
    window.create_wire(items[fuse].pins[1], items[ecu_a].pins[0])
    window.create_wire(items[ecu_a].pins[1], items[mass].pins[0])
    window.create_wire(items[ecu_a].pins[2], items[splice].pins[0])
    window.create_wire(items[splice].pins[1], items[ecu_b].pins[0])
    window.create_wire(items[ecu_b].pins[1], items[connector_a].pins[0])
    window.create_wire(items[ecu_b].pins[2], items[connector_b].pins[0])
    # pin ECU-B where the user placed it
    window.set_node_position(ecu_b, 700.0, 400.0)
    window._pinned_nodes.add(ecu_b)
    window.auto_layout()
    window.show()
    app.processEvents()
    out = REPO_ROOT / "docs" / "reports" / "night-fe-auto-layout.png"
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
