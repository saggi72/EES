"""T15 tests — real mouse/keyboard interactions on the canvas:
window/crossing selection by dragging, ortho constraint on point picks,
command-line history with Up/Down, Esc cancels, Enter repeats.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QPoint, QPointF, Qt
from PyQt6.QtTest import QTest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    win.resize(1100, 750)
    win.show()
    qtbot.wait(10)
    return win


def _two_nodes(window: MainWindow) -> tuple[str, str]:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.fit()
    return ecu_id, connector_id


def _drag(window: MainWindow, start: QPoint, end: QPoint, ctrl: bool = False) -> None:
    modifier = Qt.KeyboardModifier.ControlModifier if ctrl else Qt.KeyboardModifier.NoModifier
    viewport = window.canvas.viewport()
    mid = QPoint((start.x() + end.x()) // 2, (start.y() + end.y()) // 2)
    QTest.mousePress(viewport, Qt.MouseButton.LeftButton, modifier, start)
    QTest.mouseMove(viewport, mid)
    QTest.mouseMove(viewport, end)
    QTest.mouseRelease(viewport, Qt.MouseButton.LeftButton, modifier, end)


def test_window_selection_left_to_right(qtbot, window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    # a box that fully contains the ECU only
    ecu_rect = ecu_item.sceneBoundingRect()
    start = window.canvas.mapFromScene(ecu_rect.topLeft() - _p(-10, -10))
    end = window.canvas.mapFromScene(ecu_rect.bottomRight() + _p(10, 10))
    _drag(window, start, end, ctrl=True)
    selected = window._scene().selectedItems()
    assert ecu_item in selected
    assert connector_item not in selected


def test_crossing_selection_right_to_left(qtbot, window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    # drag right->left across both nodes: crossing selects everything touched
    start = window.canvas.mapFromScene(QPointF(400, 20))
    end = window.canvas.mapFromScene(QPointF(0, 20))
    _drag(window, start, end, ctrl=True)
    selected = window._scene().selectedItems()
    assert ecu_item in selected
    assert connector_item in selected


def _p(dx: float, dy: float):
    from PyQt6.QtCore import QPointF

    return QPointF(dx, dy)


def test_ortho_constrains_second_point(qtbot, window: MainWindow) -> None:
    ecu_id, _ = _two_nodes(window)
    item = window.node_item(ecu_id)
    assert item is not None
    item.setSelected(True)
    window.set_ortho(True)
    window.run_command("M")
    window.run_command("0,0")
    # a point far off both axes must snap to the dominant axis
    window.run_command("200,30")
    pos = window.layout_model.get(ecu_id)
    assert pos is not None
    assert pos[0] == pytest.approx(200.0, abs=5.0)
    assert pos[1] == pytest.approx(0.0, abs=5.0)


def test_command_history_up_down(qtbot, window: MainWindow) -> None:
    line = window.command_line
    line.setText("M")
    line.returnPressed.emit()
    line.setText("CO")
    line.returnPressed.emit()
    window.cancel_command()
    QTest.keyClick(line, Qt.Key.Key_Up)
    assert line.text() == "CO"
    QTest.keyClick(line, Qt.Key.Key_Up)
    assert line.text() == "M"
    QTest.keyClick(line, Qt.Key.Key_Down)
    assert line.text() == "CO"


def test_enter_repeats_last_command(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    first = window.layout_model.get(node_id)
    window.cancel_command()
    # Enter on an empty command line repeats MOVE
    window.command_line.setText("")
    window.command_line.returnPressed.emit()
    assert window.active_command() == "MOVE"
    window.run_command("0,0")
    window.run_command("100,0")
    second = window.layout_model.get(node_id)
    assert second != first


def test_escape_cancels_command_line(qtbot, window: MainWindow) -> None:
    window.run_command("M")
    assert window.active_command() == "MOVE"
    window.cancel_command()
    assert window.active_command() is None
