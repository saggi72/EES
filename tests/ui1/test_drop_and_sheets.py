"""T17 tests — palette drop path (real QDropEvent), multi-sheet data isolation,
and command point picks through real canvas clicks.
"""

from __future__ import annotations

import os

import pytest
from PyQt6.QtCore import QMimeData, QPoint, QPointF, Qt
from PyQt6.QtGui import QDropEvent
from PyQt6.QtTest import QTest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.constants import NODE_MIME  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    win.resize(1100, 750)
    win.show()
    qtbot.wait(10)
    return win


def _drop(window: MainWindow, kind: str, view_pos: QPoint) -> None:
    mime = QMimeData()
    mime.setData(NODE_MIME, kind.encode("utf-8"))
    event = QDropEvent(
        QPointF(view_pos),
        Qt.DropAction.CopyAction,
        mime,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    window.canvas.dropEvent(event)


def test_palette_drop_creates_node_at_scene_point(qtbot, window: MainWindow) -> None:
    view_pos = QPoint(60, 60)
    scene_pos = window.canvas.mapToScene(view_pos)
    _drop(window, "ECU", view_pos)
    assert len(window.project.nodes) == 1
    node = next(iter(window.project.nodes.values()))
    assert node.kind == "ECU"
    x, y = window.layout_model.get(node.id)
    assert abs(x - scene_pos.x()) <= 10.0
    assert abs(y - scene_pos.y()) <= 10.0


def test_palette_drop_unknown_kind_ignored(qtbot, window: MainWindow) -> None:
    _drop(window, "KHONG_CO", QPoint(60, 60))
    assert len(window.project.nodes) == 0


def test_sheet_switch_keeps_each_sheet_data(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.add_sheet()
    window.on_drop("CONNECTOR", 0.0, 0.0)
    assert len(window.project.nodes) == 1
    window.switch_sheet(0)
    assert len(window.project.nodes) == 1
    first_kind = next(iter(window.project.nodes.values())).kind
    assert first_kind == "ECU"
    window.switch_sheet(1)
    second_kind = next(iter(window.project.nodes.values())).kind
    assert second_kind == "CONNECTOR"


def test_move_command_with_real_clicks(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.canvas.fit()
    qtbot.wait(10)
    window.run_command("M")
    assert window.active_command() == "MOVE"
    # click the base point (node centre) then the target point
    centre = window.canvas.mapFromScene(item.sceneBoundingRect().center())
    QTest.mouseClick(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        centre,
    )
    target = centre + QPoint(40, 0)
    QTest.mouseClick(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        target,
    )
    assert window.active_command() is None
    new_pos = window.layout_model.get(node_id)
    assert new_pos != (0.0, 0.0)


def test_rotate_command_with_real_clicks(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 200.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    ecu_item.setSelected(True)
    connector_item.setSelected(True)
    window.canvas.fit()
    qtbot.wait(10)
    window.run_command("RO")
    centre = window.canvas.mapFromScene(QPointF(100.0, 20.0))
    QTest.mouseClick(
        window.canvas.viewport(),
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
        centre,
    )
    # the angle is typed on the command line
    window.command_line.setText("90")
    window.command_line.returnPressed.emit()
    assert window.active_command() is None
    # rotating 90 degrees around (100, 20) swaps the relative positions
    ecu_pos = window.layout_model.get(ecu_id)
    connector_pos = window.layout_model.get(connector_id)
    assert ecu_pos is not None and connector_pos is not None
    assert abs(ecu_pos[0] - connector_pos[0]) <= 10.0  # now stacked vertically
