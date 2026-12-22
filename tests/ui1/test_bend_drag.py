"""T4 tests — drag the wire bend handle with real mouse events (QTest on the
canvas viewport), live route update and one undoable command.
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
    return win


def _wire_two_nodes(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    return next(iter(window.project.wires))


def test_bend_handle_visible_only_when_selected(window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    item = window.wire_item(wire_id)
    assert item is not None
    assert not item.bend_handle().isVisible()
    item.setSelected(True)
    assert item.bend_handle().isVisible()


def test_drag_bend_handle_updates_route_and_undo(qtbot, window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    item = window.wire_item(wire_id)
    assert item is not None
    item.setSelected(True)
    qtbot.wait(10)
    handle = item.bend_handle()
    handle_scene = handle.scenePos()
    view_pos = window.canvas.mapFromScene(handle_scene)
    count_before = window.undo_stack.count()
    QTest.mousePress(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        view_pos,
    )
    assert item._dragging_bend
    target = view_pos + QPoint(40, 0)
    QTest.mouseMove(window.canvas.viewport(), target)
    # live update: bend follows the drag before release (40 px / zoom = mm)
    assert wire_id in window.wire_bends
    live_bend = window.wire_bends[wire_id]
    expected_mm = handle_scene.x() + 40.0 / window.canvas.zoom_level()
    assert live_bend == pytest.approx(expected_mm, abs=5.5)
    QTest.mouseRelease(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        target,
    )
    # one undoable command pushed
    assert window.undo_stack.count() == count_before + 1
    assert window.undo_stack.text(window.undo_stack.count() - 1) == "Chỉnh điểm uốn"
    window.undo_stack.undo()
    assert wire_id not in window.wire_bends


def test_bend_drag_without_movement_pushes_nothing(qtbot, window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    item = window.wire_item(wire_id)
    assert item is not None
    item.setSelected(True)
    qtbot.wait(10)
    handle_scene = item.bend_handle().scenePos()
    view_pos = window.canvas.mapFromScene(handle_scene)
    count_before = window.undo_stack.count()
    QTest.mousePress(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        view_pos,
    )
    QTest.mouseRelease(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        view_pos,
    )
    assert window.undo_stack.count() == count_before


def test_click_away_from_handle_is_not_a_bend_drag(qtbot, window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    item = window.wire_item(wire_id)
    assert item is not None
    item.setSelected(True)
    qtbot.wait(10)
    handle_scene = item.bend_handle().scenePos()
    view_pos = window.canvas.mapFromScene(
        QPointF(handle_scene.x() + 150.0, handle_scene.y() + 150.0)
    )
    QTest.mousePress(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        view_pos,
    )
    assert not item._dragging_bend
    QTest.mouseRelease(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        view_pos,
    )
