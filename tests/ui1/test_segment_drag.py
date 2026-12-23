"""T13 tests — drag the wire body (segment drag) to adjust the bend, not only
the small handle; first click selects, second drag adjusts.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QPoint, Qt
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


def _wire(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.canvas.fit()
    return next(iter(window.project.wires))


def _wire_mid_view_pos(window: MainWindow, wire_id: str) -> QPoint:
    item = window.wire_item(wire_id)
    assert item is not None
    path = item.path()
    point = path.pointAtPercent(0.5)
    return window.canvas.mapFromScene(point)


def test_first_click_selects_wire(qtbot, window: MainWindow) -> None:
    wire_id = _wire(window)
    item = window.wire_item(wire_id)
    assert item is not None
    assert not item.isSelected()
    pos = _wire_mid_view_pos(window, wire_id)
    QTest.mouseClick(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        pos,
    )
    assert item.isSelected()


def test_drag_selected_wire_body_adjusts_bend(qtbot, window: MainWindow) -> None:
    wire_id = _wire(window)
    item = window.wire_item(wire_id)
    assert item is not None
    item.setSelected(True)
    qtbot.wait(10)
    pos = _wire_mid_view_pos(window, wire_id)
    count_before = window.undo_stack.count()
    QTest.mousePress(
        window.canvas.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    assert item._dragging_bend
    target = pos + QPoint(60, 0)
    QTest.mouseMove(window.canvas.viewport(), target)
    assert wire_id in window.wire_bends
    QTest.mouseRelease(
        window.canvas.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, target
    )
    assert window.undo_stack.count() == count_before + 1
    assert window.undo_stack.text(window.undo_stack.count() - 1) == "Chỉnh điểm uốn"
    window.undo_stack.undo()
    assert wire_id not in window.wire_bends


def test_drag_unselected_wire_does_not_adjust_bend(qtbot, window: MainWindow) -> None:
    wire_id = _wire(window)
    item = window.wire_item(wire_id)
    assert item is not None
    pos = _wire_mid_view_pos(window, wire_id)
    QTest.mousePress(
        window.canvas.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    # first press only selects; it must not start a bend drag
    assert not item._dragging_bend
    QTest.mouseRelease(
        window.canvas.viewport(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, pos
    )
    assert wire_id not in window.wire_bends


def test_wire_hit_shape_is_wider_than_pen(window: MainWindow) -> None:
    # at low zoom the 0.8 mm pen is sub-pixel thin; the hit shape keeps a
    # minimum width so a click near the wire still selects it
    wire_id = _wire(window)
    item = window.wire_item(wire_id)
    assert item is not None
    assert item.shape().boundingRect().height() > item.pen().widthF()
    assert item.boundingRect().contains(item.shape().boundingRect())
