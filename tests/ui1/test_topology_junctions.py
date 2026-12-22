"""T7 tests — Schematic/Topology tabs on the same data, junction vs crossing
distinction, and wire labels that never overlap.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _two_nodes_one_wire(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    return next(iter(window.project.wires))


# ------------------------------------------------------------------- tabs
def test_view_tabs_exist(window: MainWindow) -> None:
    tabs = window._view_tabs
    assert tabs.count() == 2
    assert tabs.tabText(0) == "Schematic"
    assert tabs.tabText(1) == "Topology"


def test_topology_shows_same_data(window: MainWindow) -> None:
    _two_nodes_one_wire(window)
    window.show_topology()
    # 2 node boxes + 2 node labels + 1 wire line + 1 length label
    assert window._topology_view.item_count() == 6


def test_topology_refreshes_after_drop(window: MainWindow) -> None:
    window.show_topology()
    before = window._topology_view.item_count()
    window.on_drop("ECU", 0.0, 0.0)
    assert window._topology_view.item_count() > before


def test_topology_not_rebuilt_when_schematic_visible(window: MainWindow) -> None:
    window.show_schematic()
    window.on_drop("ECU", 0.0, 0.0)
    # topology is stale until the user switches to it
    assert window._topology_view.item_count() == 0
    window.show_topology()
    assert window._topology_view.item_count() > 0


def test_topology_theme_switch(window: MainWindow) -> None:
    _two_nodes_one_wire(window)
    window.show_topology()
    window.apply_theme("dark")
    assert window._topology_view._theme == "dark"
    window.apply_theme("light")
    assert window._topology_view._theme == "light"


# ------------------------------------------------------- junction vs crossing
def test_junction_dot_where_two_wires_share_a_pin(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.on_drop("SPLICE", 300.0, 200.0)
    ecu_id, connector_id, splice_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    splice_item = window.node_item(splice_id)
    assert ecu_item and connector_item and splice_item
    # two wires leave the same ECU pin -> that pin is a junction
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(ecu_item.pins[0], splice_item.pins[0])
    junctions = window.junction_points()
    pin_pos = ecu_item.pins[0].scenePos()
    assert any(
        abs(x - pin_pos.x()) < 0.5 and abs(y - pin_pos.y()) < 0.5 for x, y in junctions
    )


def test_no_junction_for_single_wire_pin(window: MainWindow) -> None:
    _two_nodes_one_wire(window)
    assert window.junction_points() == []


def test_crossing_detected_between_unconnected_wires(window: MainWindow) -> None:
    # wire A: horizontal at y=0; wire B: vertical crossing it, no shared pins
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 400.0, 0.0)
    window.on_drop("ECU", 200.0, -200.0)
    window.on_drop("CONNECTOR", 200.0, 200.0)
    ecu_a, connector_a, ecu_b, connector_b = list(window.project.nodes)
    item_a = window.node_item(ecu_a)
    item_b = window.node_item(connector_a)
    item_c = window.node_item(ecu_b)
    item_d = window.node_item(connector_b)
    assert item_a and item_b and item_c and item_d
    window.create_wire(item_a.pins[0], item_b.pins[0])
    window.create_wire(item_c.pins[0], item_d.pins[0])
    crossings = window.crossing_points()
    assert crossings, "expected at least one crossing between the two wires"
    junctions = window.junction_points()
    assert junctions == []


def test_canvas_overlay_receives_points(window: MainWindow) -> None:
    _two_nodes_one_wire(window)
    junctions, crossings = window.canvas.overlay_points()
    assert isinstance(junctions, list)
    assert isinstance(crossings, list)


# ---------------------------------------------------------- label anti-overlap
def test_wire_labels_do_not_overlap(window: MainWindow) -> None:
    # two wires on the same route (duplicate connection) start with identical
    # label positions -> the anti-overlap pass must separate them
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    rects = [item.label_rect() for item in window._wire_items.values()]
    assert len(rects) == 2
    for i, first in enumerate(rects):
        for second in rects[i + 1 :]:
            assert not first.intersects(second), "wire labels overlap"


def test_label_nudge_moves_label(window: MainWindow) -> None:
    wire_id = _two_nodes_one_wire(window)
    item = window.wire_item(wire_id)
    assert item is not None
    before = item.label_rect()
    item.nudge_label(6.0)
    after = item.label_rect()
    assert after.top() > before.top()
