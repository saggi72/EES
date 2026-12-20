"""UI-1 io tests: JSON save/load roundtrip (A6)."""

from pathlib import Path

import pytest

from msees.ui1.domain.model import Endpoint, Project
from msees.ui1.io.project_io import FORMAT_VERSION, load_project, save_project
from msees.ui1.scene.layout import LayoutModel


def _build() -> tuple[Project, LayoutModel, dict[str, float]]:
    project = Project()
    layout = LayoutModel()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    layout.set(ecu.id, 10.0, 20.0)
    layout.set(connector.id, 200.0, 20.0)
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
        cross_section="0.35",
        color="B",
        wire_type="FLRY-A",
    )
    return project, layout, {wire.id: 120.0}


def test_save_load_roundtrip(tmp_path: Path) -> None:
    project, layout, bends = _build()
    path = save_project(project, layout, bends, tmp_path / "project.json")
    loaded_project, loaded_layout, loaded_bends = load_project(path)
    assert set(loaded_project.nodes) == set(project.nodes)
    assert set(loaded_project.wires) == set(project.wires)
    assert loaded_project.connections() == project.connections()
    assert loaded_layout.positions == layout.positions
    assert loaded_bends == bends
    for node_id, node in project.nodes.items():
        loaded = loaded_project.nodes[node_id]
        assert loaded.kind == node.kind
        assert loaded.name == node.name
        assert [(pin.id, pin.code, pin.signal_name) for pin in loaded.pins] == [
            (pin.id, pin.code, pin.signal_name) for pin in node.pins
        ]


def test_format_version_written(tmp_path: Path) -> None:
    import json

    project, layout, bends = _build()
    path = save_project(project, layout, bends, tmp_path / "project.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == FORMAT_VERSION
    # v3: sheets list, each with engineering/layout/title_block sections
    assert "sheets" in data
    sheet = data["sheets"][0]
    assert "engineering" in sheet
    assert "layout" in sheet
    assert "title_block" in sheet


def test_load_rejects_unknown_version(tmp_path: Path) -> None:
    import json

    path = tmp_path / "bad.json"
    path.write_text(json.dumps({"format_version": 99}), encoding="utf-8")
    with pytest.raises(ValueError):
        load_project(path)
