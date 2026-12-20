"""UI-1 professional feature tests — colours, validation, clipboard, align,
auto-layout, grid, zoom-to-selection, PNG export, space-pan.
"""

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.domain.validation import validate_project  # noqa: E402
from msees.ui1.scene.colors import wire_pen_color  # noqa: E402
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


def test_wire_pen_color_mapping() -> None:
    assert wire_pen_color("R") == "#c62828"
    assert wire_pen_color("b") == "#212121"
    assert wire_pen_color("BK") == "#212121"
    assert wire_pen_color("XYZ") == "#2e7d32"  # fallback


def test_wire_item_colour_follows_attribute(window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    window.edit_wire_field(wire_id, "color", "R")
    item = window.wire_item(wire_id)
    assert item is not None
    assert item.pen().color().name() == "#c62828"


def test_validation_duplicate_connection() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    connector = project.add_node("CONNECTOR")
    endpoint_a = Endpoint(ecu.id, ecu.pins[0].id)
    endpoint_b = Endpoint(connector.id, connector.pins[0].id)
    project.add_wire(endpoint_a, endpoint_b)
    project.add_wire(endpoint_a, endpoint_b)
    issues = validate_project(project)
    errors = [issue for issue in issues if issue.severity == "ERROR"]
    assert len(errors) == 1
    assert errors[0].code == "VAL-001"


def test_validation_unconnected_pins() -> None:
    project = Project()
    project.add_node("ECU")  # 4 pins, none connected
    issues = validate_project(project)
    warnings = [issue for issue in issues if issue.severity == "WARNING"]
    assert len(warnings) == 4
    assert all(issue.code == "VAL-002" for issue in warnings)


def test_validation_panel_fills(window: MainWindow) -> None:
    _wire_two_nodes(window)
    window.run_validation()
    panel = window.validation_panel
    assert panel.rowCount() > 0
    # ECU 4 pins, 1 connected -> 3 warnings; CONNECTOR 3 pins, 1 -> 2 warnings;
    # plus VAL-003 (wire without a segment ref) -> 1 warning
    warnings = sum(
        1
        for row in range(panel.rowCount())
        if panel.item(row, 0) is not None and panel.item(row, 0).text() == "WARNING"
    )
    assert warnings == 6


def test_copy_paste_nodes_and_wires(window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    ecu_id, connector_id = list(window.project.nodes)
    window.node_item(ecu_id).setSelected(True)  # type: ignore[union-attr]
    window.node_item(connector_id).setSelected(True)  # type: ignore[union-attr]
    window.copy_selection()
    window.paste_clipboard()
    assert len(window.project.nodes) == 4
    assert len(window.project.wires) == 2
    # new UUIDs, same attributes
    new_wire_ids = [wid for wid in window.project.wires if wid != wire_id]
    assert len(new_wire_ids) == 1
    # undo the paste
    window.undo_stack.undo()
    assert len(window.project.nodes) == 2
    assert len(window.project.wires) == 1


def test_align_left(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 100.0)
    ids = list(window.project.nodes)
    for nid in ids:
        window.node_item(nid).setSelected(True)  # type: ignore[union-attr]
    window.align_selected("left")
    xs = {window.layout_model.get(nid)[0] for nid in ids}
    assert len(xs) == 1
    window.undo_stack.undo()
    assert window.layout_model.get(ids[1])[0] == 300.0


def test_align_top(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 100.0)
    ids = list(window.project.nodes)
    for nid in ids:
        window.node_item(nid).setSelected(True)  # type: ignore[union-attr]
    window.align_selected("top")
    ys = {window.layout_model.get(nid)[1] for nid in ids}
    assert len(ys) == 1


def test_auto_layout(window: MainWindow) -> None:
    for kind in ("ECU", "CONNECTOR", "SPLICE", "FUSE", "MASS"):
        window.on_drop(kind, 0.0, 0.0)
    window.auto_layout()
    positions = [window.layout_model.get(nid) for nid in window.project.nodes]
    assert len(set(positions)) == 5
    window.undo_stack.undo()


def test_grid_toggle(window: MainWindow) -> None:
    assert window.canvas.grid_visible() is True
    window.canvas.set_grid_visible(False)
    assert window.canvas.grid_visible() is False
    window.canvas.set_grid_visible(True)
    assert window.canvas.grid_visible() is True


def test_zoom_to_selection(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    nid = next(iter(window.project.nodes))
    window.node_item(nid).setSelected(True)  # type: ignore[union-attr]
    before = window.canvas.zoom_level()
    window.canvas.zoom_to_selection()
    assert window.canvas.zoom_level() != before


def test_export_png(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "schematic.png"
    assert window.export_png(path) is True
    assert path.exists()
    assert path.stat().st_size > 0


def test_space_pan(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    canvas = window.canvas
    hbar = canvas.horizontalScrollBar()
    assert hbar is not None
    before = hbar.value()

    class _KeyEvent:
        def __init__(self, key: int) -> None:
            self._key = key

        def key(self) -> int:
            return self._key

        def isAutoRepeat(self) -> bool:
            return False

        def accept(self) -> None:
            pass

    canvas.keyPressEvent(_KeyEvent(Qt.Key.Key_Space))  # type: ignore[arg-type]
    press = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(500.0, 400.0),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(press)
    move = QMouseEvent(
        QEvent.Type.MouseMove,
        QPointF(420.0, 400.0),
        Qt.MouseButton.NoButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseMoveEvent(move)
    release = QMouseEvent(
        QEvent.Type.MouseButtonRelease,
        QPointF(420.0, 400.0),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mouseReleaseEvent(release)
    canvas.keyReleaseEvent(_KeyEvent(Qt.Key.Key_Space))  # type: ignore[arg-type]
    assert hbar.value() != before
