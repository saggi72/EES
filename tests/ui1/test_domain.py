"""UI-1 domain tests: model, label convention, architecture (no Qt in domain/scene)."""

from pathlib import Path

import pytest

from msees.ui1.domain.label import format_wire_label
from msees.ui1.domain.model import DEFAULT_PINS, NODE_KINDS, Endpoint, Project


def test_add_node_all_kinds() -> None:
    project = Project()
    for kind in NODE_KINDS:
        node = project.add_node(kind)
        assert node.kind == kind
        assert len(node.pins) == len(DEFAULT_PINS[kind])
        assert node.id in project.nodes


def test_add_wire_and_connections() -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
        cross_section="0.35",
        color="B",
        wire_type="FLRY-A",
    )
    assert wire.id in project.wires
    assert len(project.connections()) == 1
    assert project.endpoint_label(wire.endpoint_a) == "ECU-A.1"


def test_wire_rejects_self_endpoint() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    endpoint = Endpoint(ecu.id, ecu.pins[0].id)
    with pytest.raises(ValueError):
        project.add_wire(endpoint, endpoint)


def test_remove_node_removes_attached_wires() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    connector = project.add_node("CONNECTOR")
    project.add_wire(Endpoint(ecu.id, ecu.pins[0].id), Endpoint(connector.id, connector.pins[0].id))
    project.remove_node(ecu.id)
    assert ecu.id not in project.nodes
    assert project.wires == {}


def test_wire_label_convention() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    connector = project.add_node("CONNECTOR")
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
        cross_section="0.35",
        color="B",
        wire_type="FLRY-A",
    )
    assert format_wire_label(wire) == "912/5_0.35 B FLRY-A"


def test_wire_label_partial_fields() -> None:
    project = Project()
    ecu = project.add_node("ECU")
    connector = project.add_node("CONNECTOR")
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        wire_number="W-1",
        color="R",
    )
    assert format_wire_label(wire) == "W-1 R"


def test_domain_and_scene_have_no_qt_imports() -> None:
    root = Path(__file__).resolve().parents[2] / "src" / "msees" / "ui1"
    for package in ("domain", "scene", "io"):
        for path in (root / package).glob("*.py"):
            text = path.read_text(encoding="utf-8")
            assert "PyQt6" not in text, f"{path} must not import PyQt6"
