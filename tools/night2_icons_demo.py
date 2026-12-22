"""Capture a screenshot showing toolbar icons, palette icons, a locked node
and an error wire (validation state)."""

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
    window.on_drop("SPLICE", 200.0, 220.0)
    ecu_id, connector_id, splice_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    # lock the splice node
    splice_item = window.node_item(splice_id)
    assert splice_item is not None
    splice_item.setSelected(True)
    window.toggle_lock_selected()
    # corrupt the connector pin so the wire becomes an open end (ERROR)
    window.project.nodes[connector_id].pins.pop(0)
    window.run_validation()
    window.canvas.fit()
    window.show()
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
