"""T20 tests — deleting a node that owns a connector pair: the pair is removed
with the node and restored by undo (regression test for the undo gap).
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.commands.commands import AddConnectorPairCommand  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _paired(window: MainWindow) -> tuple[str, str, str]:
    window.on_drop("CONNECTOR", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    first, second = list(window.project.nodes)
    first_item = window.node_item(first)
    second_item = window.node_item(second)
    assert first_item and second_item
    pair = window.project.add_connector_pair(
        first,
        second,
        [(first_item.pins[0].pin_id, second_item.pins[0].pin_id)],
        name="B01<->A02",
    )
    window.undo_stack.push(AddConnectorPairCommand(window, pair))
    return first, second, pair.id


def test_delete_node_removes_its_pair(window: MainWindow) -> None:
    first, _, pair_id = _paired(window)
    item = window.node_item(first)
    assert item is not None
    item.setSelected(True)
    window.delete_selection()
    assert first not in window.project.nodes
    assert pair_id not in window.project.connector_pairs


def test_undo_delete_restores_pair(window: MainWindow) -> None:
    first, second, pair_id = _paired(window)
    item = window.node_item(first)
    assert item is not None
    item.setSelected(True)
    window.delete_selection()
    window.undo_stack.undo()
    assert first in window.project.nodes
    assert pair_id in window.project.connector_pairs
    pair = window.project.connector_pairs[pair_id]
    assert {pair.node_a_id, pair.node_b_id} == {first, second}
    # the dashed pair item is rendered again
    assert window._pair_items.get(pair_id) is not None


def test_redo_delete_removes_pair_again(window: MainWindow) -> None:
    first, _, pair_id = _paired(window)
    item = window.node_item(first)
    assert item is not None
    item.setSelected(True)
    window.delete_selection()
    window.undo_stack.undo()
    window.undo_stack.redo()
    assert first not in window.project.nodes
    assert pair_id not in window.project.connector_pairs


def test_undo_delete_restores_wire_bend(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    window.set_wire_bend(wire_id, 170.0)
    wire_item = window.wire_item(wire_id)
    assert wire_item is not None
    wire_item.setSelected(True)
    window.delete_selection()
    assert wire_id not in window.project.wires
    window.undo_stack.undo()
    assert wire_id in window.project.wires
    assert window.wire_bends.get(wire_id) == pytest.approx(170.0)
