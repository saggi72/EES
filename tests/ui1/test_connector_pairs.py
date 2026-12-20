"""F-B tests — inline connector pairs: net traversal, JIG traversal, JSON.

Sample schematic: ECU1 -> B01.1 <-> A02.1 -> SPLICE -> ECU2, ECU3.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.commands.commands import AddConnectorPairCommand  # noqa: E402
from msees.ui1.domain.jig import derive_jig, jig_scope  # noqa: E402
from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.io.netlist_io import build_nets  # noqa: E402
from msees.ui1.io.project_io import FORMAT_VERSION, load_project, save_project  # noqa: E402
from msees.ui1.scene.layout import LayoutModel  # noqa: E402
from msees.ui1.ui.connector_pair_dialog import ConnectorPairDialog  # noqa: E402
from msees.ui1.ui.jig_dialog import external_nets  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


def _build_pair_schematic() -> tuple[Project, LayoutModel, dict[str, str]]:
    """ECU1 -> B01.1 <-> A02.1 -> SPLICE.P1 -> ECU2.1, ECU3.1."""
    project = Project()
    layout = LayoutModel()
    ecu1 = project.add_node("ECU", name="ECU1")
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    splice = project.add_node("SPLICE", name="SP1")
    ecu2 = project.add_node("ECU", name="ECU2")
    ecu3 = project.add_node("ECU", name="ECU3")
    for index, node in enumerate((ecu1, b01, a02, splice, ecu2, ecu3)):
        layout.set(node.id, float(index * 100), 0.0)
    project.add_wire(Endpoint(ecu1.id, ecu1.pins[0].id), Endpoint(b01.id, b01.pins[0].id))
    pair = project.add_connector_pair(
        b01.id,
        a02.id,
        [(b01.pins[0].id, a02.pins[0].id)],
        name="B01-A02",
    )
    project.add_wire(Endpoint(a02.id, a02.pins[0].id), Endpoint(splice.id, splice.pins[0].id))
    project.add_wire(Endpoint(splice.id, splice.pins[0].id), Endpoint(ecu2.id, ecu2.pins[0].id))
    project.add_wire(Endpoint(splice.id, splice.pins[0].id), Endpoint(ecu3.id, ecu3.pins[0].id))
    ids = {
        "ecu1": ecu1.id,
        "b01": b01.id,
        "a02": a02.id,
        "splice": splice.id,
        "ecu2": ecu2.id,
        "ecu3": ecu3.id,
        "pair": pair.id,
    }
    return project, layout, ids


def test_add_connector_pair_and_mating_endpoint() -> None:
    project = Project()
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    pair = project.add_connector_pair(
        b01.id,
        a02.id,
        [(b01.pins[0].id, a02.pins[1].id), (b01.pins[1].id, a02.pins[0].id)],
        name="B01-A02",
    )
    assert pair.name == "B01-A02"
    assert len(pair.links) == 2
    assert project.mating_endpoint(b01.id, b01.pins[0].id) == Endpoint(a02.id, a02.pins[1].id)
    assert project.mating_endpoint(a02.id, a02.pins[1].id) == Endpoint(b01.id, b01.pins[0].id)
    assert project.mating_endpoint(b01.id, b01.pins[2].id) is None
    assert project.pair_for_pin(a02.id, a02.pins[0].id) is pair


def test_add_connector_pair_rejects_invalid_links() -> None:
    project = Project()
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    with pytest.raises(ValueError):
        project.add_connector_pair(b01.id, b01.id, [])
    with pytest.raises(ValueError):
        project.add_connector_pair(b01.id, a02.id, [("missing", a02.pins[0].id)])
    with pytest.raises(ValueError):
        project.add_connector_pair(
            b01.id,
            a02.id,
            [(b01.pins[0].id, a02.pins[0].id), (b01.pins[0].id, a02.pins[1].id)],
        )


def test_net_through_pair_and_splice_is_one_net() -> None:
    project, _layout, _ids = _build_pair_schematic()
    nets = build_nets(project)
    assert len(nets) == 1
    assert set(nets[0]["endpoints"]) == {  # type: ignore[arg-type]
        "ECU1.1",
        "B01.1",
        "A02.1",
        "SP1.P1",
        "ECU2.1",
        "ECU3.1",
    }


def test_net_without_pair_splits() -> None:
    project, _layout, ids = _build_pair_schematic()
    project.remove_connector_pair(ids["pair"])
    nets = build_nets(project)
    assert len(nets) == 2
    endpoint_sets = [set(net["endpoints"]) for net in nets]  # type: ignore[arg-type]
    assert {"ECU1.1", "B01.1"} in endpoint_sets
    assert {"A02.1", "SP1.P1", "ECU2.1", "ECU3.1"} in endpoint_sets


def test_jig_traces_pair_to_far_ecu() -> None:
    project, layout, ids = _build_pair_schematic()
    result = derive_jig(project, layout, [ids["ecu1"]])
    kept_names = {node.name for node in result.project.nodes.values()}
    assert kept_names == {"ECU1", "B01", "A02", "SP1", "ECU2", "ECU3"}
    assert result.external_count == 0
    assert len(result.project.wires) == 4
    assert len(result.project.connector_pairs) == 1
    cloned_pair = next(iter(result.project.connector_pairs.values()))
    assert cloned_pair.name == "B01-A02"
    cloned_nodes = {node.id: node for node in result.project.nodes.values()}
    assert cloned_nodes[cloned_pair.node_a_id].name == "B01"
    assert cloned_nodes[cloned_pair.node_b_id].name == "A02"
    link = cloned_pair.links[0]
    assert link.pin_a_id in {pin.id for pin in cloned_nodes[cloned_pair.node_a_id].pins}
    assert link.pin_b_id in {pin.id for pin in cloned_nodes[cloned_pair.node_b_id].pins}


def test_jig_pair_traversal_reaches_far_ecu_without_splice() -> None:
    """ECU1 -> B01 <-> A02 -> ECU2: traversal through the pair is essential."""
    project = Project()
    layout = LayoutModel()
    ecu1 = project.add_node("ECU", name="ECU1")
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    ecu2 = project.add_node("ECU", name="ECU2")
    project.add_wire(Endpoint(ecu1.id, ecu1.pins[0].id), Endpoint(b01.id, b01.pins[0].id))
    project.add_connector_pair(b01.id, a02.id, [(b01.pins[0].id, a02.pins[0].id)])
    project.add_wire(Endpoint(a02.id, a02.pins[0].id), Endpoint(ecu2.id, ecu2.pins[0].id))
    result = derive_jig(project, layout, [ecu1.id])
    assert {node.name for node in result.project.nodes.values()} == {
        "ECU1",
        "B01",
        "A02",
        "ECU2",
    }
    assert result.external_count == 0
    assert len(result.project.connector_pairs) == 1


def test_jig_pair_not_reached_not_kept() -> None:
    project = Project()
    layout = LayoutModel()
    ecu1 = project.add_node("ECU", name="ECU1")
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    ecu2 = project.add_node("ECU", name="ECU2")
    ecu3 = project.add_node("ECU", name="ECU3")
    project.add_wire(Endpoint(ecu1.id, ecu1.pins[0].id), Endpoint(b01.id, b01.pins[0].id))
    project.add_connector_pair(b01.id, a02.id, [(b01.pins[0].id, a02.pins[0].id)])
    project.add_wire(Endpoint(a02.id, a02.pins[0].id), Endpoint(ecu2.id, ecu2.pins[0].id))
    kept, pair_ids = jig_scope(project, [ecu3.id])
    assert kept == {ecu3.id}
    assert pair_ids == set()
    result = derive_jig(project, layout, [ecu3.id])
    assert {node.name for node in result.project.nodes.values()} == {"ECU3"}
    assert result.project.connector_pairs == {}


def test_save_load_preserves_connector_pairs(tmp_path: Path) -> None:
    project, layout, _ids = _build_pair_schematic()
    path = save_project(project, layout, {}, tmp_path / "project.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == FORMAT_VERSION == 3
    assert "sheets" in data
    loaded, loaded_layout, _bends = load_project(path)
    assert set(loaded.connector_pairs) == set(project.connector_pairs)
    for pair_id, pair in project.connector_pairs.items():
        loaded_pair = loaded.connector_pairs[pair_id]
        assert loaded_pair.name == pair.name
        assert loaded_pair.node_a_id == pair.node_a_id
        assert loaded_pair.node_b_id == pair.node_b_id
        assert [(link.pin_a_id, link.pin_b_id) for link in loaded_pair.links] == [
            (link.pin_a_id, link.pin_b_id) for link in pair.links
        ]
    assert loaded_layout.positions == layout.positions
    assert loaded.connections() == project.connections()


def test_load_v1_project_without_pairs(tmp_path: Path) -> None:
    project, layout, _ids = _build_pair_schematic()
    path = save_project(project, layout, {}, tmp_path / "project.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    # v1: single-sheet layout with top-level engineering/layout sections
    sheet = data["sheets"][0]
    v1_data = {
        "format_version": 1,
        "engineering": sheet["engineering"],
        "layout": sheet["layout"],
    }
    v1_data["engineering"].pop("connector_pairs")
    v1_path = tmp_path / "project_v1.json"
    v1_path.write_text(json.dumps(v1_data), encoding="utf-8")
    loaded, _loaded_layout, _bends = load_project(v1_path)
    assert loaded.connector_pairs == {}
    assert set(loaded.nodes) == set(project.nodes)
    assert set(loaded.wires) == set(project.wires)


def test_remove_node_removes_pairs() -> None:
    project = Project()
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    project.add_connector_pair(b01.id, a02.id, [(b01.pins[0].id, a02.pins[0].id)])
    project.remove_node(b01.id)
    assert project.connector_pairs == {}


def test_external_nets_ignores_pair_traced_net() -> None:
    project, _layout, ids = _build_pair_schematic()
    assert external_nets(project, [ids["ecu1"]]) == []
    project.remove_connector_pair(ids["pair"])
    rows = external_nets(project, [ids["ecu1"]])
    assert len(rows) == 2  # ECU1->B01 and A02->SP1 now leave the kept set


def test_connector_pair_dialog_auto_matches_pins(qtbot) -> None:
    project = Project()
    b01 = project.add_node("CONNECTOR", name="B01")
    a02 = project.add_node("CONNECTOR", name="A02")
    dialog = ConnectorPairDialog(project)
    qtbot.addWidget(dialog)
    assert dialog.node_a_id() == b01.id
    assert dialog.node_b_id() == a02.id
    links = dialog.selected_links()
    assert len(links) == 3  # default pins 1/2/3 match by code
    assert (b01.pins[0].id, a02.pins[0].id) in links
    assert dialog.pair_name() == "B01<->A02"


def test_connector_pair_command_undo_redo(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("CONNECTOR", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    a_id, b_id = list(window.project.nodes)
    node_a = window.project.nodes[a_id]
    node_b = window.project.nodes[b_id]
    pair = window.project.add_connector_pair(
        a_id, b_id, [(node_a.pins[0].id, node_b.pins[0].id)]
    )
    window.project.connector_pairs.pop(pair.id)
    window.undo_stack.push(AddConnectorPairCommand(window, pair))
    assert pair.id in window.project.connector_pairs
    assert pair.id in window._pair_items
    assert window._pair_items[pair.id].label_text() == pair.name
    window.undo_stack.undo()
    assert pair.id not in window.project.connector_pairs
    assert pair.id not in window._pair_items
    window.undo_stack.redo()
    assert pair.id in window.project.connector_pairs
    assert pair.id in window._pair_items


def test_open_project_renders_pairs(qtbot, tmp_path: Path) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("CONNECTOR", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    a_id, b_id = list(window.project.nodes)
    node_a = window.project.nodes[a_id]
    node_b = window.project.nodes[b_id]
    pair = window.project.add_connector_pair(
        a_id, b_id, [(node_a.pins[0].id, node_b.pins[0].id)]
    )
    window.insert_connector_pair(pair)
    path = tmp_path / "project.json"
    window.save_to(path)
    reopened = MainWindow()
    qtbot.addWidget(reopened)
    reopened.open_from(path)
    assert len(reopened.project.connector_pairs) == 1
    assert len(reopened._pair_items) == 1
