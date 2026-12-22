"""T10 tests — drawing layers: show/hide, lock, assign nodes, persistence.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.io.project_io import load_book, save_book  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _two_nodes(window: MainWindow) -> tuple[str, str]:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    return ecu_id, connector_id


# ---------------------------------------------------------------- default
def test_default_layer_exists(window: MainWindow) -> None:
    assert "Schematic" in window.project.layers
    layer = window.project.layer("Schematic")
    assert layer.visible and not layer.locked


def test_layers_panel_lists_layers(window: MainWindow) -> None:
    panel = window._layers_panel
    assert panel.rowCount() == 1
    assert panel.item(0, 0).text() == "Schematic"


# ------------------------------------------------------------- visibility
def test_hide_layer_hides_nodes_and_wires(window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    window.set_layer_visible("Schematic", False)
    assert not ecu_item.isVisible()
    assert not connector_item.isVisible()
    wire_item = window.wire_item(wire_id)
    assert wire_item is not None
    assert not wire_item.isVisible()
    window.set_layer_visible("Schematic", True)
    assert ecu_item.isVisible()
    assert wire_item.isVisible()


def test_hidden_layer_does_not_hide_other_layer(window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    connector_item.setSelected(True)
    window.assign_selected_to_layer("Notes")
    window.set_layer_visible("Notes", False)
    assert ecu_item.isVisible()
    assert not connector_item.isVisible()


# ------------------------------------------------------------------- lock
def test_lock_layer_prevents_delete(window: MainWindow) -> None:
    ecu_id, _ = _two_nodes(window)
    item = window.node_item(ecu_id)
    assert item is not None
    window.set_layer_locked("Schematic", True)
    item.setSelected(True)
    window.delete_selection()
    assert ecu_id in window.project.nodes


def test_lock_layer_prevents_move_command(window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.set_layer_locked("Schematic", True)
    ecu_item.setSelected(True)
    connector_item.setSelected(True)
    old = window.layout_model.get(ecu_id)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    assert window.layout_model.get(ecu_id) == old


def test_unlock_layer_restores_move(window: MainWindow) -> None:
    ecu_id, _ = _two_nodes(window)
    item = window.node_item(ecu_id)
    assert item is not None
    window.set_layer_locked("Schematic", True)
    window.set_layer_locked("Schematic", False)
    item.setSelected(True)
    old = window.layout_model.get(ecu_id)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    assert window.layout_model.get(ecu_id) != old


def test_layer_lock_does_not_overwrite_node_lock_flag(window: MainWindow) -> None:
    ecu_id, _ = _two_nodes(window)
    window.set_layer_locked("Schematic", True)
    # the model flag stays False: only the effective (item) lock is on
    assert window.project.nodes[ecu_id].locked is False
    window.set_layer_locked("Schematic", False)
    assert window.project.nodes[ecu_id].locked is False


# ------------------------------------------------------------- assignment
def test_assign_selected_to_new_layer(window: MainWindow) -> None:
    ecu_id, connector_id = _two_nodes(window)
    item = window.node_item(connector_id)
    assert item is not None
    item.setSelected(True)
    window.assign_selected_to_layer("Notes")
    assert window.project.nodes[connector_id].layer == "Notes"
    assert window.project.nodes[ecu_id].layer == "Schematic"
    assert "Notes" in window.project.layers
    assert window._layers_panel.rowCount() == 2


def test_assign_layer_is_undoable(window: MainWindow) -> None:
    _, connector_id = _two_nodes(window)
    item = window.node_item(connector_id)
    assert item is not None
    item.setSelected(True)
    window.assign_selected_to_layer("Notes")
    window.undo_stack.undo()
    assert window.project.nodes[connector_id].layer == "Schematic"


def test_assign_without_selection_reports(window: MainWindow) -> None:
    _two_nodes(window)
    window.assign_selected_to_layer("Notes")
    bar = window.statusBar()
    assert bar is not None
    assert "Chọn nút" in bar.currentMessage()


# ------------------------------------------------------------ persistence
def test_layers_persist_in_project_json(window: MainWindow, tmp_path: Path) -> None:
    _, connector_id = _two_nodes(window)
    item = window.node_item(connector_id)
    assert item is not None
    item.setSelected(True)
    window.assign_selected_to_layer("Notes")
    window.set_layer_visible("Notes", False)
    window.set_layer_locked("Notes", True)
    path = tmp_path / "layers.msees"
    save_book(window.book, path)
    loaded = load_book(path)
    project = loaded.active().project
    assert project.nodes[connector_id].layer == "Notes"
    notes = project.layer("Notes")
    assert not notes.visible
    assert notes.locked


def test_old_project_without_layers_gets_default(tmp_path: Path) -> None:
    import json

    path = tmp_path / "old.msees"
    data = {
        "format_version": 3,
        "active_sheet": 0,
        "sheets": [
            {
                "id": "s1",
                "name": "Sheet-01",
                "title_block": {},
                "engineering": {"nodes": [], "wires": [], "connector_pairs": []},
                "layout": {"positions": {}, "wire_bends": {}},
            }
        ],
    }
    path.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_book(path)
    assert "Schematic" in loaded.active().project.layers


# ---------------------------------------------------------------- panel UI
def test_panel_checkbox_toggles_visibility(window: MainWindow) -> None:
    from PyQt6.QtCore import Qt

    _two_nodes(window)
    panel = window._layers_panel
    visible_item = panel.item(0, 1)
    assert visible_item is not None
    visible_item.setCheckState(Qt.CheckState.Unchecked)
    assert not window.project.layer("Schematic").visible
    visible_item.setCheckState(Qt.CheckState.Checked)
    assert window.project.layer("Schematic").visible


def test_panel_checkbox_toggles_lock(window: MainWindow) -> None:
    from PyQt6.QtCore import Qt

    _two_nodes(window)
    panel = window._layers_panel
    locked_item = panel.item(0, 2)
    assert locked_item is not None
    locked_item.setCheckState(Qt.CheckState.Checked)
    assert window.layer_locked("Schematic")
    locked_item.setCheckState(Qt.CheckState.Unchecked)
    assert not window.layer_locked("Schematic")
