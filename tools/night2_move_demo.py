"""Capture the MOVE command in progress: prompt, crosshair, snap marker."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtCore import QEvent, QPointF, QSettings, Qt  # noqa: E402
from PyQt6.QtGui import QMouseEvent  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    settings = QSettings(str(Path(argv[2])), QSettings.Format.IniFormat)
    window = MainWindow(settings=settings)
    window.on_drop("ECU", 40.0, 40.0)
    window.on_drop("CONNECTOR", 320.0, 40.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.show()
    app.processEvents()
    window.canvas.fit()
    app.processEvents()
    # select the connector and start MOVE
    connector_item.setSelected(True)
    window.run_command("M")
    # hover near the ECU pin so the snap marker shows
    pin_pos = ecu_item.pins[0].scenePos()
    view_pos = window.canvas.mapFromScene(QPointF(pin_pos.x() + 3.0, pin_pos.y() + 2.0))
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(view_pos),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    window.canvas.mouseMoveEvent(move)
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved}) command={window.active_command()}")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
