"""T3 tests — window selection (left->right, fully inside) and crossing
selection (right->left, touching), driven by real Ctrl+drag mouse events.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _drag_select(canvas, start: tuple[float, float], end: tuple[float, float]) -> None:
    """Ctrl+drag from *start* to *end* (scene coordinates)."""
    start_pos = canvas.mapFromScene(QPointF(*start))
    end_pos = canvas.mapFromScene(QPointF(*end))
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(start_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(end_pos),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseMoveEvent(move)
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(end_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseReleaseEvent(release)


def _selected_node_ids(window: MainWindow) -> set[str]:
    from msees.ui1.ui.items import NodeItem

    return {
        item.node_id
        for item in window._scene().selectedItems()
        if isinstance(item, NodeItem)
    }


def test_window_selection_requires_full_containment(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    # left->right box that fully contains the ECU but only touches the connector
    _drag_select(window.canvas, (-20.0, -20.0), (200.0, 100.0))
    assert _selected_node_ids(window) == {ecu_id}
    assert connector_id not in _selected_node_ids(window)


def test_crossing_selection_selects_touched(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    # right->left box that touches both nodes but contains neither fully
    _drag_select(window.canvas, (330.0, 30.0), (10.0, 20.0))
    assert _selected_node_ids(window) == {ecu_id, connector_id}


def test_selection_mode_reported_during_drag(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    start_pos = canvas.mapFromScene(QPointF(-50.0, -50.0))
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(start_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mousePressEvent(press)
    right_pos = canvas.mapFromScene(QPointF(100.0, 100.0))
    move_right = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(right_pos),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseMoveEvent(move_right)
    assert canvas.selection_mode() == "window"
    left_pos = canvas.mapFromScene(QPointF(-100.0, 100.0))
    move_left = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(left_pos),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseMoveEvent(move_left)
    assert canvas.selection_mode() == "crossing"
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(left_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.ControlModifier,
    )
    canvas.mouseReleaseEvent(release)
    assert canvas.selection_mode() is None


def test_window_selection_selects_wire_inside(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    # a big window box around everything selects the wire too
    _drag_select(window.canvas, (-50.0, -50.0), (500.0, 200.0))
    from msees.ui1.ui.items import WireItem

    wire_ids = {
        item.wire_id
        for item in window._scene().selectedItems()
        if isinstance(item, WireItem)
    }
    assert wire_id in wire_ids


def test_plain_drag_still_pans(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    hbar = canvas.horizontalScrollBar()
    assert hbar is not None
    before = hbar.value()
    start_pos = canvas.mapFromScene(QPointF(-300.0, -300.0))
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(start_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(press)
    moved_pos = QPointF(start_pos) - QPointF(80.0, 0.0)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        moved_pos,
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        moved_pos,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseReleaseEvent(release)
    assert hbar.value() != before
