"""UI-1 window tests (A1–A8) — pytest-qt, offscreen.

A1 no overlap on drop · A2 wire mode · A3 move keeps connections ·
A4 property edit updates label · A5 undo/redo chain · A7 table sync ·
A8 zoom/fit/coords.
"""

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QEvent, QPoint, QPointF, Qt
from PyQt6.QtGui import QMouseEvent, QWheelEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.items import NodeItem, PinItem, WireItem  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _click_pin(canvas, pin_item: PinItem) -> None:
    pos = canvas.mapFromScene(pin_item.scenePos())
    event = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(event)


def _first_pin(window: MainWindow, node_id: str) -> PinItem:
    item = window.node_item(node_id)
    assert item is not None
    return item.pins[0]


def test_drop_six_nodes_no_overlap(window: MainWindow) -> None:
    for kind in ("ECU", "CONNECTOR", "SPLICE", "FUSE", "MASS", "CROSS_REF"):
        window.on_drop(kind, 100.0, 100.0)
    assert len(window.project.nodes) == 6
    rects = window.node_rects()
    for i, (x1, y1, w1, h1) in enumerate(rects):
        for j, (x2, y2, w2, h2) in enumerate(rects):
            if i == j:
                continue
            overlap = x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1
            assert not overlap, f"nodes {i} and {j} overlap"


def test_wire_mode_creates_wire(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    assert len(window.project.wires) == 1
    wire = next(iter(window.project.wires.values()))
    item = window.wire_item(wire.id)
    assert item is not None
    assert not item.path().isEmpty()


def test_move_keeps_connections(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    wire = next(iter(window.project.wires.values()))
    item = window.wire_item(wire.id)
    assert item is not None
    before_connections = window.project.connections()
    before_start = item.path().pointAtPercent(0.0)
    window.set_node_position(ecu_id, 50.0, 80.0)
    assert window.project.connections() == before_connections
    after_start = item.path().pointAtPercent(0.0)
    assert after_start != before_start


def test_edit_property_updates_label(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    wire = next(iter(window.project.wires.values()))
    window.edit_wire_field(wire.id, "segment_ref", "912/5")
    window.edit_wire_field(wire.id, "cross_section", "0.35")
    window.edit_wire_field(wire.id, "color", "B")
    window.edit_wire_field(wire.id, "wire_type", "FLRY-A")
    item = window.wire_item(wire.id)
    assert item is not None
    assert item.label_text() == "912/5_0.35 B FLRY-A"


def test_undo_redo_chain(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    wire = next(iter(window.project.wires.values()))
    window.set_node_position(ecu_id, 50.0, 80.0)
    window.edit_wire_field(wire.id, "color", "R")
    window.node_item(ecu_id).setSelected(True)
    window.delete_selection()
    assert ecu_id not in window.project.nodes
    assert connector_id in window.project.nodes
    assert window.project.wires == {}
    # undo the delete: node + wire come back
    window.undo_stack.undo()
    assert ecu_id in window.project.nodes
    assert len(window.project.wires) == 1
    # undo the edit: colour restored
    window.undo_stack.undo()
    assert window.project.wires[wire.id].color == ""
    # undo the wire: no wires left
    window.undo_stack.undo()
    assert window.project.wires == {}
    # undo both drops: empty project
    window.undo_stack.undo()
    window.undo_stack.undo()
    assert window.project.nodes == {}
    # redo everything: back to the deleted state
    while window.undo_stack.canRedo():
        window.undo_stack.redo()
    assert ecu_id not in window.project.nodes
    assert connector_id in window.project.nodes
    assert window.project.wires == {}


def test_table_selection_sync(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    wire = next(iter(window.project.wires.values()))
    # table -> canvas
    window.wire_table.cellClicked.emit(0, 0)
    item = window.wire_item(wire.id)
    assert item is not None
    assert item.isSelected()
    # canvas -> table
    window.canvas.scene().clearSelection()
    node_item = window.node_item(ecu_id)
    assert node_item is not None
    node_item.setSelected(True)
    assert window.pin_table.currentRow() >= 0


def test_zoom_fit_coords(window: MainWindow, qtbot) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    before = canvas.zoom_level()
    wheel = QWheelEvent(
        QPointF(100.0, 100.0),
        QPointF(100.0, 100.0),
        QPoint(0, 0),
        QPoint(0, 120),
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
        Qt.ScrollPhase.NoScrollPhase,
        False,
    )
    canvas.wheelEvent(wheel)
    assert canvas.zoom_level() > before
    canvas.fit()
    assert canvas.zoom_level() > 0
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(50.0, 50.0),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    with qtbot.waitSignal(canvas.coords_changed, timeout=1000) as blocker:
        canvas.mouseMoveEvent(move)
    assert len(blocker.args) == 2


def test_save_open_roundtrip_window(window: MainWindow, tmp_path: Path) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.canvas.set_wire_mode(True)
    _click_pin(window.canvas, _first_pin(window, ecu_id))
    _click_pin(window.canvas, _first_pin(window, connector_id))
    path = tmp_path / "ui1.json"
    window.save_to(path)
    connections = window.project.connections()
    positions = dict(window.layout_model.positions)
    window.open_from(path)
    assert window.project.connections() == connections
    assert window.layout_model.positions == positions
    assert len(window.node_items()) == 2


def test_node_item_type(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert isinstance(item, NodeItem)
    assert len(item.pins) == 4
    wire_items = [i for i in window.canvas.scene().items() if isinstance(i, WireItem)]
    assert wire_items == []


def test_pan_with_middle_button(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    hbar = canvas.horizontalScrollBar()
    assert hbar is not None
    before = hbar.value()
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(100.0, 100.0),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(60.0, 100.0),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.MiddleButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(60.0, 100.0),
        Qt.MouseButton.MiddleButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseReleaseEvent(release)
    assert hbar.value() != before


def test_duplicate_selection(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.duplicate_selection()
    assert len(window.project.nodes) == 2
    clone_id = next(nid for nid in window.project.nodes if nid != node_id)
    clone = window.project.nodes[clone_id]
    assert clone.name.endswith("(copy)")
    assert len(clone.pins) == 4
    window.undo_stack.undo()
    assert len(window.project.nodes) == 1


def test_pan_with_left_drag_on_empty_space(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    hbar = canvas.horizontalScrollBar()
    assert hbar is not None
    before = hbar.value()
    empty = QPointF(600.0, 500.0)  # far from any item
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        empty,
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(520.0, 500.0),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(520.0, 500.0),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseReleaseEvent(release)
    assert hbar.value() != before
