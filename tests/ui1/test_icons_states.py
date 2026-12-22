"""T5 tests — SVG icon set, toolbar/palette icons + tooltips, locked and error
visual states, lock persistence in the project JSON.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from PyQt6.QtGui import QAction

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.model import NODE_KINDS  # noqa: E402
from msees.ui1.io.project_io import load_book, save_book  # noqa: E402
from msees.ui1.ui.icons import (  # noqa: E402
    NODE_ICONS,
    available_icons,
    icon,
    icon_path,
    node_icon,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


# --------------------------------------------------------------------- icons
def test_icon_files_exist_with_license() -> None:
    names = available_icons()
    assert len(names) >= 30
    assert (icon_path("wire").parent / "LICENSE").exists()
    for kind in NODE_KINDS:
        assert NODE_ICONS[kind] in names, f"missing icon for {kind}"


def test_icon_loads_non_null(qapp) -> None:
    for name in available_icons():
        loaded = icon(name)
        assert not loaded.isNull(), f"icon {name} failed to load"
        assert not loaded.pixmap(24, 24).isNull()


def test_node_icon_for_every_kind(qapp) -> None:
    for kind in NODE_KINDS:
        assert not node_icon(kind).isNull()
    assert node_icon("KHONG_CO").isNull()


# ------------------------------------------------------------------- toolbar
def test_toolbar_actions_have_icons_and_tooltips(window: MainWindow) -> None:
    actions = [action for action in window.findChildren(QAction) if action.text()]
    toolbar_actions = [action for action in actions if not action.icon().isNull()]
    assert len(toolbar_actions) >= 15
    for action in toolbar_actions:
        assert action.toolTip(), f"action {action.text()} has no tooltip"


def test_toolbar_tooltips_mention_shortcuts(window: MainWindow) -> None:
    tips = {action.text(): action.toolTip() for action in window.findChildren(QAction)}
    assert "Ctrl+S" in tips["Lưu"]
    assert "Ctrl+O" in tips["Mở"]
    assert "F5" in tips["Kiểm tra"]
    assert "F3" in tips["Bắt điểm"]
    assert "F7" in tips["Lưới"]
    assert "F8" in tips["Trực giao"]
    assert "Ctrl+L" in tips["Khoá"]


def test_palette_items_have_icons(window: MainWindow) -> None:
    palette = window._palette
    assert palette.count() == len(NODE_KINDS)
    for row in range(palette.count()):
        item = palette.item(row)
        assert item is not None
        assert not item.icon().isNull(), f"palette row {row} has no icon"
        assert item.toolTip()


# -------------------------------------------------------------- locked state
def test_lock_toggle_and_undo(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.toggle_lock_selected()
    assert item.is_locked()
    assert window.project.nodes[node_id].locked
    window.undo_stack.undo()
    assert not item.is_locked()
    window.undo_stack.redo()
    assert item.is_locked()


def test_locked_node_cannot_be_deleted(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.toggle_lock_selected()
    window.delete_selection()
    assert node_id in window.project.nodes
    bar = window.statusBar()
    assert bar is not None
    assert "khoá" in bar.currentMessage()


def test_locked_node_skipped_by_move_command(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    ecu_item.setSelected(True)
    window.toggle_lock_selected()
    ecu_item.setSelected(True)
    connector_item.setSelected(True)
    old_ecu = window.layout_model.get(ecu_id)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    assert window.layout_model.get(ecu_id) == old_ecu
    x, _ = window.layout_model.get(connector_id)
    assert x == pytest.approx(400.0, abs=5.5)


def test_locked_flag_persists_in_project_json(window: MainWindow, tmp_path: Path) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.toggle_lock_selected()
    path = tmp_path / "locked.msees"
    save_book(window.book, path)
    loaded = load_book(path)
    assert loaded.sheet(window.book.active().id).project.nodes[node_id].locked


# --------------------------------------------------------------- error state
def test_validation_marks_error_wire_red(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    # simulate corrupt data: drop the connector pin so the wire end is open
    connector = window.project.nodes[connector_id]
    connector.pins.pop(0)
    window.run_validation()
    item = window.wire_item(wire_id)
    assert item is not None
    assert item.has_error()


def test_validation_clears_error_after_fix(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    connector = window.project.nodes[connector_id]
    removed_pin = connector.pins.pop(0)
    window.run_validation()
    item = window.wire_item(wire_id)
    assert item is not None and item.has_error()
    connector.pins.insert(0, removed_pin)
    window.run_validation()
    assert not item.has_error()


def test_node_error_state_setter(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    assert not item.has_error()
    item.set_error(True)
    assert item.has_error()
    item.set_error(False)
    assert not item.has_error()
