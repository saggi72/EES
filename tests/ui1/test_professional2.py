"""UI-1 feature set 2 tests — wire length, stats, find, CSV, context menu,
zoom label, drag wire pin->pin, wire table length column.
"""

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.scene.routes import route_points, wire_length  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _wire_two_nodes(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item is not None and connector_item is not None
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.canvas.set_wire_mode(False)
    return next(iter(window.project.wires))


def test_wire_length_orthogonal() -> None:
    points = route_points((0.0, 0.0), (100.0, 50.0))
    assert wire_length(points) == 150.0


def test_wire_length_zero() -> None:
    assert wire_length([]) == 0.0
    assert wire_length([(0.0, 0.0)]) == 0.0


def test_stats_label_updates(window: MainWindow) -> None:
    _wire_two_nodes(window)
    text = window.stats_label.text()
    assert "2 nút" in text
    assert "1 dây" in text
    assert "mm" in text


def test_wire_table_length_column(window: MainWindow) -> None:
    _wire_two_nodes(window)
    table = window.wire_table
    assert table.columnCount() == 4
    length_item = table.item(0, 3)
    assert length_item is not None
    assert float(length_item.text()) > 0.0


def test_find_node(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.find_edit.setText("conn")
    window.find_node()
    connector_id = next(
        nid for nid, node in window.project.nodes.items() if node.kind == "CONNECTOR"
    )
    item = window.node_item(connector_id)
    assert item is not None
    assert item.isSelected()


def test_find_node_not_found(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.find_edit.setText("zzz")
    window.find_node()
    assert not any(item.isSelected() for item in window.node_items())


def test_export_csv(window: MainWindow, tmp_path: Path) -> None:
    wire_id = _wire_two_nodes(window)
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.edit_wire_field(wire_id, "cross_section", "0.35")
    window.edit_wire_field(wire_id, "color", "B")
    window.edit_wire_field(wire_id, "wire_type", "FLRY-A")
    path = tmp_path / "wires.csv"
    assert window.export_csv(path) is True
    content = path.read_text(encoding="utf-8-sig")
    assert "912/5_0.35 B FLRY-A" in content
    assert "Dài (mm)" in content


def test_context_menu_build(window: MainWindow) -> None:
    menu = window.build_context_menu()
    labels = [action.text() for action in menu.actions() if not action.isSeparator()]
    assert "Sao chép" in labels
    assert "Dán" in labels
    assert "Xoá" in labels
    assert "Kiểm tra" in labels


def test_zoom_label_updates(window: MainWindow) -> None:
    window.canvas.zoom_changed.emit(3.0)
    assert "300%" in window.zoom_label.text()


def test_drag_wire_pin_to_pin(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    canvas = window.canvas
    canvas.set_wire_mode(True)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item is not None and connector_item is not None
    pin_a = ecu_item.pins[0]
    pin_b = connector_item.pins[0]
    press_pos = canvas.mapFromScene(pin_a.scenePos())
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(press_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(canvas.mapFromScene(pin_b.scenePos())),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    release_pos = canvas.mapFromScene(pin_b.scenePos())
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(release_pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseReleaseEvent(release)
    assert len(window.project.wires) == 1
    assert canvas._wire_preview is None  # preview removed after release
