"""Capture wire-mode drag preview and a validation-error state."""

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

from msees.ui1.domain.model import Endpoint  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    settings = QSettings(str(Path(argv[2])), QSettings.Format.IniFormat)
    window = MainWindow(settings=settings)
    window.on_drop("ECU", 40.0, 20.0)
    window.on_drop("CONNECTOR", 300.0, 20.0)
    window.on_drop("BATTERY", 40.0, 120.0)
    window.on_drop("MASS", 300.0, 120.0)
    ecu_id, connector_id, battery_id, mass_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    battery = window.project.nodes[battery_id]
    mass = window.project.nodes[mass_id]
    assert ecu_item and connector_item
    # a valid wire
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    # a short-circuit wire (validation error)
    short = window.project.add_wire(
        Endpoint(battery.id, battery.pins[0].id), Endpoint(mass.id, mass.pins[0].id)
    )
    window.insert_wire(short)
    window.run_validation()
    window.show()
    app.processEvents()
    window.canvas.fit()
    app.processEvents()
    # start a wire drag from the ECU pin 1 and hover mid-air
    window.set_wire_mode(True)
    pin = ecu_item.pins[1]
    start = window.canvas.mapFromScene(pin.scenePos())
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(start),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    window.canvas.mousePressEvent(press)
    hover = QPointF(start.x() + 120, start.y() + 60)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        hover,
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    window.canvas.mouseMoveEvent(move)
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved})")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
