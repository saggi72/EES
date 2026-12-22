"""Capture the Topology tab with junction dot and crossing gap."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    window = MainWindow()
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("CONNECTOR", 320.0, 60.0)
    window.on_drop("SPLICE", 320.0, 220.0)
    window.on_drop("ECU", 200.0, -160.0)
    window.on_drop("CONNECTOR", 200.0, 260.0)
    ecu_a, connector_a, splice, ecu_b, connector_b = list(window.project.nodes)
    item_a = window.node_item(ecu_a)
    item_b = window.node_item(connector_a)
    item_c = window.node_item(splice)
    item_d = window.node_item(ecu_b)
    item_e = window.node_item(connector_b)
    assert item_a and item_b and item_c and item_d and item_e
    window.create_wire(item_a.pins[0], item_b.pins[0])
    window.create_wire(item_a.pins[0], item_c.pins[0])  # junction at ECU pin 0
    window.create_wire(item_d.pins[0], item_e.pins[0])  # crosses the first wire
    window.show_topology()
    window.show()
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
