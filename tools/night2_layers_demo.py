"""Capture the layers dock with a hidden layer and a locked layer."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtCore import QSettings  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    settings = QSettings(str(Path(argv[2])), QSettings.Format.IniFormat)
    window = MainWindow(settings=settings)
    window.on_drop("ECU", 40.0, 40.0)
    window.on_drop("CONNECTOR", 300.0, 40.0)
    window.on_drop("SPLICE", 200.0, 180.0)
    ecu_id, connector_id, splice_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    splice_item = window.node_item(splice_id)
    assert ecu_item and connector_item and splice_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    # splice goes to a "Notes" layer that is hidden
    splice_item.setSelected(True)
    window.assign_selected_to_layer("Notes")
    window.set_layer_visible("Notes", False)
    # Schematic layer locked
    window.set_layer_locked("Schematic", True)
    window._layers_dock.show()
    window.show()
    app.processEvents()
    window.canvas.fit()
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
