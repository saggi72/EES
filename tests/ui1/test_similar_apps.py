"""UI-1 similar-app feature tests — auto numbering, netlist, BOM, PDF,
find & replace, history dock, VAL-003.
"""

import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.validation import validate_project  # noqa: E402
from msees.ui1.io.netlist_io import build_nets  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _wire_two_nodes(window: MainWindow) -> str:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    return next(iter(window.project.wires))


def test_auto_number_wires(window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    window.auto_number_wires()
    assert window.project.wires[wire_id].segment_ref == "912/1"
    # undoable
    window.undo_stack.undo()
    assert window.project.wires[wire_id].segment_ref == ""


def test_auto_number_skips_numbered(window: MainWindow) -> None:
    wire_id = _wire_two_nodes(window)
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.auto_number_wires()
    assert window.project.wires[wire_id].segment_ref == "912/5"


def test_val003_wire_missing_number() -> None:
    from msees.ui1.domain.model import Endpoint, Project

    project = Project()
    ecu = project.add_node("ECU")
    connector = project.add_node("CONNECTOR")
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
    )
    issues = validate_project(project)
    val003 = [issue for issue in issues if issue.code == "VAL-003"]
    assert len(val003) == 1
    assert val003[0].severity == "WARNING"


def test_netlist_merges_shared_endpoints(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.on_drop("SPLICE", 150.0, 200.0)
    ecu_id, connector_id, splice_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    splice_item = window.node_item(splice_id)
    assert ecu_item and connector_item and splice_item
    window.create_wire(ecu_item.pins[0], splice_item.pins[0])
    window.create_wire(splice_item.pins[0], connector_item.pins[0])
    nets = build_nets(window.project)
    assert len(nets) == 1  # both wires share the splice pin -> one net
    assert len(nets[0]["endpoints"]) == 3


def test_netlist_export(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "netlist.json"
    assert window.export_netlist(path) is True
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == 1
    assert len(data["nets"]) == 1


def test_bom_export(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "bom.xlsx"
    assert window.export_bom(path) is True
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True)
    assert workbook.sheetnames == ["Connectors", "Wires", "Summary"]
    summary = list(workbook["Summary"].iter_rows(min_row=2, values_only=True))
    assert ("Nút", 2) in summary
    assert ("Dây", 1) in summary


def test_pdf_export(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "schematic.pdf"
    assert window.export_pdf(path) is True
    assert path.exists()
    assert path.stat().st_size > 1000
    assert path.read_bytes()[:5] == b"%PDF-"


def test_replace_signal(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    ecu_id = next(iter(window.project.nodes))
    node = window.project.nodes[ecu_id]
    node.pins[0].signal_name = "IGN"
    count = window.replace_signal("IGN", "IGN_SW")
    assert count == 1
    assert node.pins[0].signal_name == "IGN_SW"


def test_replace_signal_empty_find(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    assert window.replace_signal("", "X") == 0


def test_history_dock_fills(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    window.show_history_dock()
    assert window._history_list.count() == 2
    assert "Thả nút" in window._history_list.item(0).text()


def test_export_records_netlist(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    window.export_netlist(tmp_path / "n.json")
    names = [record.name for record in window._registry.records]
    assert "n.json" in names
