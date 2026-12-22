"""Capture the dark theme screenshot (toolbar, canvas, panels)."""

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
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("CONNECTOR", 320.0, 60.0)
    window.on_drop("SPLICE", 200.0, 220.0)
    ecu_id, connector_id = list(window.project.nodes)[:2]
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.apply_theme("dark")
    window.canvas.fit()
    window.show()
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved}) theme={window.theme()}")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
