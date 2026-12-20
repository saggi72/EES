"""F-E tests — deterministic auto-layout with pinned nodes and one-step undo.

Acceptance: three sample schematics of different sizes; no node overlap,
connections unchanged, two runs give the same result, pinned nodes stay put,
and the whole arrangement is undone in one step.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.scene.geometry import node_size  # noqa: E402
from msees.ui1.scene.layout import LayoutModel  # noqa: E402
from msees.ui1.scene.layout_engine import compute_auto_layout, zone_of  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


def _build_small() -> Project:
    """3 nodes: battery -> fuse -> ECU."""
    project = Project()
    battery = project.add_node("BATTERY", name="B1")
    fuse = project.add_node("FUSE", name="F1")
    ecu = project.add_node("ECU", name="ECU-A")
    project.add_wire(Endpoint(battery.id, battery.pins[0].id), Endpoint(fuse.id, fuse.pins[0].id))
    project.add_wire(Endpoint(fuse.id, fuse.pins[1].id), Endpoint(ecu.id, ecu.pins[0].id))
    return project


def _build_medium() -> Project:
    """8 nodes: two ECUs, fuse, mass, splice, two connectors, battery."""
    project = Project()
    battery = project.add_node("BATTERY", name="B1")
    fuse = project.add_node("FUSE", name="F1")
    mass = project.add_node("MASS", name="M1")
    ecu_a = project.add_node("ECU", name="ECU-A")
    ecu_b = project.add_node("ECU", name="ECU-B")
    splice = project.add_node("SPLICE", name="SP1")
    connector_a = project.add_node("CONNECTOR", name="X1")
    connector_b = project.add_node("CONNECTOR", name="X2")
    project.add_wire(Endpoint(battery.id, battery.pins[0].id), Endpoint(fuse.id, fuse.pins[0].id))
    project.add_wire(Endpoint(fuse.id, fuse.pins[1].id), Endpoint(ecu_a.id, ecu_a.pins[0].id))
    project.add_wire(Endpoint(ecu_a.id, ecu_a.pins[1].id), Endpoint(mass.id, mass.pins[0].id))
    project.add_wire(Endpoint(ecu_a.id, ecu_a.pins[2].id), Endpoint(splice.id, splice.pins[0].id))
    project.add_wire(Endpoint(splice.id, splice.pins[1].id), Endpoint(ecu_b.id, ecu_b.pins[0].id))
    project.add_wire(
        Endpoint(ecu_b.id, ecu_b.pins[1].id), Endpoint(connector_a.id, connector_a.pins[0].id)
    )
    project.add_wire(
        Endpoint(ecu_b.id, ecu_b.pins[2].id), Endpoint(connector_b.id, connector_b.pins[0].id)
    )
    return project


def _build_large() -> Project:
    """17 nodes: 4 ECUs, power chain, 3 splices, 4 connectors, load, cross-ref."""
    project = Project()
    battery = project.add_node("BATTERY", name="B1")
    fuse = project.add_node("FUSE", name="F1")
    mass = project.add_node("MASS", name="M1")
    ground = project.add_node("GROUND", name="G1")
    ecus = [project.add_node("ECU", name=f"ECU-{letter}") for letter in "ABCD"]
    splices = [project.add_node("SPLICE", name=f"SP{index}") for index in range(1, 4)]
    connectors = [project.add_node("CONNECTOR", name=f"X{index}") for index in range(1, 5)]
    load = project.add_node("LOAD", name="L1")
    cross = project.add_node("CROSS_REF", name="CR1")
    project.add_wire(Endpoint(battery.id, battery.pins[0].id), Endpoint(fuse.id, fuse.pins[0].id))
    project.add_wire(Endpoint(fuse.id, fuse.pins[1].id), Endpoint(ecus[0].id, ecus[0].pins[0].id))
    project.add_wire(Endpoint(ecus[0].id, ecus[0].pins[1].id), Endpoint(mass.id, mass.pins[0].id))
    project.add_wire(
        Endpoint(ecus[0].id, ecus[0].pins[2].id), Endpoint(splices[0].id, splices[0].pins[0].id)
    )
    project.add_wire(
        Endpoint(splices[0].id, splices[0].pins[1].id), Endpoint(ecus[1].id, ecus[1].pins[0].id)
    )
    project.add_wire(
        Endpoint(ecus[1].id, ecus[1].pins[1].id), Endpoint(splices[1].id, splices[1].pins[0].id)
    )
    project.add_wire(
        Endpoint(splices[1].id, splices[1].pins[1].id), Endpoint(ecus[2].id, ecus[2].pins[0].id)
    )
    project.add_wire(
        Endpoint(ecus[2].id, ecus[2].pins[1].id), Endpoint(splices[2].id, splices[2].pins[0].id)
    )
    project.add_wire(
        Endpoint(splices[2].id, splices[2].pins[1].id), Endpoint(ecus[3].id, ecus[3].pins[0].id)
    )
    project.add_wire(
        Endpoint(ecus[3].id, ecus[3].pins[1].id), Endpoint(ground.id, ground.pins[0].id)
    )
    for index, connector in enumerate(connectors):
        ecu = ecus[index % len(ecus)]
        project.add_wire(
            Endpoint(ecu.id, ecu.pins[2].id),
            Endpoint(connector.id, connector.pins[0].id),
        )
    project.add_wire(Endpoint(ecus[1].id, ecus[1].pins[2].id), Endpoint(load.id, load.pins[0].id))
    project.add_wire(Endpoint(ecus[2].id, ecus[2].pins[2].id), Endpoint(cross.id, cross.pins[0].id))
    return project


def _overlapping_pairs(
    project: Project, positions: dict[str, tuple[float, float]]
) -> list[tuple[str, str]]:
    """Return node id pairs whose rectangles overlap."""
    rects = {}
    for node_id, node in project.nodes.items():
        x, y = positions[node_id]
        width, height = node_size(node)
        rects[node_id] = (x, y, width, height)
    overlaps: list[tuple[str, str]] = []
    ids = list(rects)
    for index, first in enumerate(ids):
        ax, ay, aw, ah = rects[first]
        for second in ids[index + 1 :]:
            bx, by, bw, bh = rects[second]
            if ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah:
                overlaps.append((first, second))
    return overlaps


@pytest.mark.parametrize(
    "builder,expected_nodes",
    [(_build_small, 3), (_build_medium, 8), (_build_large, 17)],
)
def test_auto_layout_no_overlap_and_deterministic(builder, expected_nodes: int) -> None:
    project = builder()
    assert len(project.nodes) == expected_nodes
    layout = LayoutModel()
    first = compute_auto_layout(project, layout)
    assert len(first) == expected_nodes
    assert _overlapping_pairs(project, first) == []
    second = compute_auto_layout(project, layout)
    assert first == second  # same input -> same output


@pytest.mark.parametrize("builder", [_build_small, _build_medium, _build_large])
def test_auto_layout_zones(builder) -> None:
    project = builder()
    positions = compute_auto_layout(project, LayoutModel())
    left_x = [positions[n.id][0] for n in project.nodes.values() if zone_of(n.kind) == 0]
    middle_x = [positions[n.id][0] for n in project.nodes.values() if zone_of(n.kind) == 1]
    bottom_y = [positions[n.id][1] for n in project.nodes.values() if zone_of(n.kind) == 2]
    assert left_x and middle_x
    assert max(left_x) < min(middle_x)  # sources left of ECU/trace column
    if bottom_y:
        middle_bottom = max(
            positions[n.id][1] + node_size(n)[1]
            for n in project.nodes.values()
            if zone_of(n.kind) == 1
        )
        assert min(bottom_y) > middle_bottom  # connectors below


def test_auto_layout_keeps_connections(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    for kind, x, y in (
        ("ECU", 500.0, 400.0),
        ("CONNECTOR", 10.0, 10.0),
        ("FUSE", 300.0, 300.0),
        ("MASS", 700.0, 100.0),
    ):
        window.on_drop(kind, x, y)
    ecu_id, connector_id, fuse_id, mass_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    fuse_item = window.node_item(fuse_id)
    mass_item = window.node_item(mass_id)
    assert ecu_item and connector_item and fuse_item and mass_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.create_wire(fuse_item.pins[1], ecu_item.pins[1])
    window.create_wire(ecu_item.pins[2], mass_item.pins[0])
    before = window.project.connections()
    window.auto_layout()
    assert window.project.connections() == before
    assert len(window.project.wires) == 3


def test_auto_layout_pinned_node_stays(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.on_drop("FUSE", 0.0, 200.0)
    ecu_id, connector_id, fuse_id = list(window.project.nodes)
    window.set_node_position(ecu_id, 775.0, 555.0)
    window._pinned_nodes.add(ecu_id)
    window.auto_layout()
    assert window.layout_model.get(ecu_id) == (775.0, 555.0)
    # the other nodes moved away from their drop positions
    assert window.layout_model.get(connector_id) != (300.0, 0.0)
    assert window.layout_model.get(fuse_id) != (0.0, 200.0)
    # no overlap with the pinned node either
    positions = {nid: window.layout_model.get(nid) for nid in window.project.nodes}
    assert _overlapping_pairs(window.project, positions) == []


def test_auto_layout_single_undo_step(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 500.0, 400.0)
    window.on_drop("CONNECTOR", 10.0, 10.0)
    window.on_drop("FUSE", 300.0, 300.0)
    before = {nid: window.layout_model.get(nid) for nid in window.project.nodes}
    index_before = window.undo_stack.index()
    window.auto_layout()
    after = {nid: window.layout_model.get(nid) for nid in window.project.nodes}
    assert after != before
    assert window.undo_stack.index() == index_before + 1  # one step
    window.undo_stack.undo()
    restored = {nid: window.layout_model.get(nid) for nid in window.project.nodes}
    assert restored == before


def test_toggle_pin_selected(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 0.0, 0.0)
    ecu_id = next(iter(window.project.nodes))
    item = window.node_item(ecu_id)
    assert item is not None
    item.setSelected(True)
    window.toggle_pin_selected()
    assert ecu_id in window._pinned_nodes
    window.toggle_pin_selected()
    assert ecu_id not in window._pinned_nodes
