"""Capture a screenshot with the crossing selection box visible mid-drag."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC = REPO_ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from PyQt6.QtCore import QEvent, QPointF, Qt  # noqa: E402
from PyQt6.QtGui import QMouseEvent  # noqa: E402
from PyQt6.QtWidgets import QApplication  # noqa: E402

from msees.ui1.ui.window import MainWindow  # noqa: E402


def main(argv: list[str]) -> int:
    app = QApplication(argv)
    window = MainWindow()
    window.on_drop("ECU", 40.0, 60.0)
    window.on_drop("CONNECTOR", 320.0, 60.0)
    window.on_drop("SPLICE", 200.0, 220.0)
    window.canvas.fit()
    window.show()
    app.processEvents()
    canvas = window.canvas
    start = canvas.mapFromScene(QPointF(420.0, 260.0))
    end = canvas.mapFromScene(QPointF(120.0, 40.0))
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(start),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(end),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseMoveEvent(move)
    app.processEvents()
    out = Path(argv[1])
    saved = window.grab().save(str(out))
    print(f"screenshot saved: {out} (ok={saved}) mode={canvas.selection_mode()}")
    return 0 if saved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
