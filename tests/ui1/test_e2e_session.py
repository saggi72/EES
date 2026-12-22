"""E2E user-scenario tests — a full session driven through real UI actions:
drop nodes, wire them, edit properties, save, reopen, undo/redo, validate.

These exercise the whole stack (window -> commands -> models -> IO) the way a
user would, without calling internal helpers where a real action exists.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QEvent, QPointF, Qt
from PyQt6.QtGui import QMouseEvent

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    win.resize(1100, 750)
    win.show()
    qtbot.wait(10)  # let the viewport lay out before mapping scene positions
    return win


def _click_pin(canvas, pin_item) -> None:
    pos = canvas.mapFromScene(pin_item.scenePos())
    event = QMouseEvent(
        QEvent.Type.MouseButtonPress,
        QPointF(pos),
        Qt.MouseButton.LeftButton,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    canvas.mousePressEvent(event)


def test_full_user_session(qtbot, window: MainWindow, tmp_path: Path) -> None:
    """Create -> wire -> edit -> save -> reopen -> undo/redo -> validate."""
    # 1. drop three nodes from the palette
    window.on_drop("ECU", 40.0, 40.0)
    window.on_drop("CONNECTOR", 320.0, 40.0)
    window.on_drop("FUSE", 180.0, 200.0)
    assert len(window.project.nodes) == 3
    ecu_id, connector_id, fuse_id = list(window.project.nodes)
    window.canvas.fit()  # make every pin reachable by a real click
    qtbot.wait(10)

    # 2. wire ECU pin 0 -> FUSE IN, FUSE OUT -> CONNECTOR pin 0 (wire mode clicks)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    fuse_item = window.node_item(fuse_id)
    assert ecu_item and connector_item and fuse_item
    window.set_wire_mode(True)
    _click_pin(window.canvas, ecu_item.pins[0])
    _click_pin(window.canvas, fuse_item.pins[0])
    _click_pin(window.canvas, fuse_item.pins[1])
    _click_pin(window.canvas, connector_item.pins[0])
    window.set_wire_mode(False)
    assert len(window.project.wires) == 2

    # 3. edit the first wire's attributes through the properties panel
    first_wire_id = next(iter(window.project.wires))
    window.select_wire_on_canvas(first_wire_id)
    props = window._properties
    props.segment_ref.setText("912/5")
    props.segment_ref.editingFinished.emit()
    props.cross_section.setText("0.35")
    props.cross_section.editingFinished.emit()
    props.color.setText("B")
    props.color.editingFinished.emit()
    wire = window.project.wires[first_wire_id]
    assert wire.segment_ref == "912/5"
    assert wire.cross_section == "0.35"
    assert wire.color == "B"

    # 4. rename the ECU through the panel
    window.select_node_on_canvas(ecu_id)
    props.node_name.setText("ECU-MAIN")
    props.node_name.editingFinished.emit()
    assert window.project.nodes[ecu_id].name == "ECU-MAIN"

    # 5. save and reopen
    path = tmp_path / "session.msees"
    window.save_to(path)
    assert path.exists()
    window.open_from(path)
    assert len(window.project.nodes) == 3
    assert len(window.project.wires) == 2
    reopened_wire = window.project.wires[first_wire_id]
    assert reopened_wire.segment_ref == "912/5"
    assert window.project.nodes[ecu_id].name == "ECU-MAIN"

    # 6. undo/redo across a move
    moved_id = connector_id
    item = window.node_item(moved_id)
    assert item is not None
    old_pos = window.layout_model.get(moved_id)
    item.setSelected(True)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,50")
    new_pos = window.layout_model.get(moved_id)
    assert new_pos != old_pos
    window.undo_stack.undo()
    assert window.layout_model.get(moved_id) == old_pos
    window.undo_stack.redo()
    assert window.layout_model.get(moved_id) == new_pos

    # 7. validation runs and reports the unconnected pins as warnings
    window.run_validation()
    panel = window.validation_panel
    assert panel.rowCount() > 0


def test_wire_mode_toolbar_toggle_syncs(qtbot, window: MainWindow) -> None:
    """The W command and the toolbar toggle stay in sync."""
    window.run_command("W")
    assert window.canvas.wire_mode()
    assert window._wire_action.isChecked()
    window.run_command("W")
    assert not window.canvas.wire_mode()
    assert not window._wire_action.isChecked()


def test_escape_cancels_and_keeps_selection(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.run_command("M")
    window.canvas.keyPressEvent(_key_event(Qt.Key.Key_Escape))
    assert window.active_command() is None
    assert item.isSelected()


def _key_event(key: int):
    class _KeyEvent:
        def __init__(self, key: int) -> None:
            self._key = key

        def key(self) -> int:
            return self._key

        def isAutoRepeat(self) -> bool:
            return False

        def accept(self) -> None:
            pass

    return _KeyEvent(key)


def test_undo_after_sheet_switch_does_not_crash(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.add_sheet()
    window.on_drop("CONNECTOR", 0.0, 0.0)
    window.undo_stack.undo()
    window.undo_stack.redo()
    # switching back keeps both sheets intact
    window.switch_sheet(0)
    assert len(window.book.sheets) == 2


def test_delete_selected_via_key(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.delete_selection()
    assert node_id not in window.project.nodes
    window.undo_stack.undo()
    assert node_id in window.project.nodes


def test_copy_paste_roundtrip(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.copy_selection()
    window.paste_clipboard()
    assert len(window.project.nodes) == 2
    names = sorted(node.name for node in window.project.nodes.values())
    assert names[0] != names[1]  # the clone gets a distinct name


def test_zoom_and_fit_keep_scene_visible(qtbot, window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.canvas.fit()
    zoom_after_fit = window.canvas.zoom_level()
    assert zoom_after_fit > 0
    window.canvas.zoom_in()
    assert window.canvas.zoom_level() > zoom_after_fit
    window.canvas.zoom_out()
    assert window.canvas.zoom_level() < zoom_after_fit * 1.01
