"""T12 edge-case tests — undo of node deletion restores wires, group copy/paste
keeps internal wires, commands without selection report, rename to duplicate
name is caught by validation.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.validation import validate_project  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _wired_pair(window: MainWindow) -> tuple[str, str, str]:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    return ecu_id, connector_id, wire_id


def test_delete_node_undo_restores_wire(window: MainWindow) -> None:
    ecu_id, connector_id, wire_id = _wired_pair(window)
    item = window.node_item(ecu_id)
    assert item is not None
    item.setSelected(True)
    window.delete_selection()
    assert ecu_id not in window.project.nodes
    assert wire_id not in window.project.wires
    window.undo_stack.undo()
    assert ecu_id in window.project.nodes
    assert wire_id in window.project.wires
    wire = window.project.wires[wire_id]
    assert wire.endpoint_a.node_id == ecu_id
    assert wire.endpoint_b.node_id == connector_id
    # the wire item is rendered again
    assert window.wire_item(wire_id) is not None


def test_group_copy_paste_keeps_internal_wire(window: MainWindow) -> None:
    ecu_id, connector_id, wire_id = _wired_pair(window)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    ecu_item.setSelected(True)
    connector_item.setSelected(True)
    window.copy_selection()
    window.paste_clipboard()
    assert len(window.project.nodes) == 4
    assert len(window.project.wires) == 2
    # the pasted wire connects the two clones, not the originals
    original = window.project.wires[wire_id]
    pasted = next(wire for wire in window.project.wires.values() if wire.id != wire_id)
    assert pasted.endpoint_a.node_id != original.endpoint_a.node_id
    assert pasted.endpoint_b.node_id != original.endpoint_b.node_id
    clone_ids = {pasted.endpoint_a.node_id, pasted.endpoint_b.node_id}
    assert clone_ids <= set(window.project.nodes)


def test_move_without_selection_reports(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("100,0")
    bar = window.statusBar()
    assert bar is not None
    assert "Chọn đối tượng" in bar.currentMessage()


def test_rotate_without_selection_reports(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.run_command("RO")
    window.run_command("0,0")
    window.run_command("90")
    bar = window.statusBar()
    assert bar is not None
    assert "Chọn đối tượng" in bar.currentMessage()


def test_rename_to_duplicate_is_caught(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    window.edit_node_name(connector_id, window.project.nodes[ecu_id].name)
    issues = validate_project(window.project)
    assert any(issue.code == "VAL-011" for issue in issues)


def test_rename_is_undoable(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    old_name = window.project.nodes[node_id].name
    window.edit_node_name(node_id, "ECU-X")
    assert window.project.nodes[node_id].name == "ECU-X"
    window.undo_stack.undo()
    assert window.project.nodes[node_id].name == old_name


def test_wire_bend_survives_node_move(window: MainWindow) -> None:
    ecu_id, connector_id, wire_id = _wired_pair(window)
    window.set_wire_bend(wire_id, 170.0)
    item = window.node_item(connector_id)
    assert item is not None
    item.setSelected(True)
    window.run_command("M")
    window.run_command("0,0")
    window.run_command("0,100")
    # the manual bend is kept when the node moves
    assert window.wire_bends.get(wire_id) == pytest.approx(170.0)


def test_duplicate_selection_gets_unique_name(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    node_id = next(iter(window.project.nodes))
    item = window.node_item(node_id)
    assert item is not None
    item.setSelected(True)
    window.duplicate_selection()
    names = sorted(node.name for node in window.project.nodes.values())
    assert len(names) == 2
    assert names[0] != names[1]


def test_zoom_to_selection_focuses_item(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 2000.0, 0.0)
    ecu_id, _ = list(window.project.nodes)
    item = window.node_item(ecu_id)
    assert item is not None
    item.setSelected(True)
    window.canvas.zoom_to_selection()
    # the selected node is inside the visible scene rect of the view
    visible = window.canvas.mapToScene(window.canvas.viewport().rect()).boundingRect()
    assert visible.intersects(item.sceneBoundingRect())
