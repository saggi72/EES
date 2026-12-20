"""UI-1 DXF/Excel tests — export L2, roundtrip, window integration.

DXF: export -> ezdxf audit clean -> import recreates wires (snap to pins).
Excel: export -> openpyxl reads sheets -> import rebuilds nodes/wires.
"""

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.io.excel_io import export_xlsx, import_xlsx  # noqa: E402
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
    assert ecu_item is not None and connector_item is not None
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    return next(iter(window.project.wires))


def test_dxf_export_l2(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "schematic.dxf"
    assert window.export_dxf(path) is True
    import ezdxf

    document = ezdxf.readfile(path)
    auditor = document.audit()
    assert len(auditor.errors) == 0
    modelspace = document.modelspace()
    layers = {entity.dxf.layer for entity in modelspace}
    assert "NODES" in layers
    assert "WIRES" in layers
    assert "TEXT" in layers
    assert document.header["$INSUNITS"] == 4  # mm


def test_dxf_export_entity_counts(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "schematic.dxf"
    window.export_dxf(path)
    import ezdxf

    document = ezdxf.readfile(path)
    modelspace = document.modelspace()
    node_entities = [e for e in modelspace if e.dxf.layer == "NODES"]
    wire_entities = [e for e in modelspace if e.dxf.layer == "WIRES"]
    # 2 node rectangles + 7 pin circles (ECU 4 + CONNECTOR 3)
    assert len(node_entities) == 9
    # 1 wire polyline
    assert len(wire_entities) == 1


def test_dxf_roundtrip_recreates_wire(window: MainWindow, tmp_path: Path) -> None:
    wire_id = _wire_two_nodes(window)
    path = tmp_path / "schematic.dxf"
    window.export_dxf(path)
    window.remove_wire(wire_id)
    assert window.project.wires == {}
    wires, report = window.import_dxf(path)
    assert report.wires_created == 1
    assert report.skipped == 0
    assert len(window.project.wires) == 1
    # undoable: undo removes the imported wire
    window.undo_stack.undo()
    assert window.project.wires == {}


def test_dxf_import_reports_unsupported(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "schematic.dxf"
    window.export_dxf(path)
    wires, report = window.import_dxf(path)
    # node rectangles, pin circles and texts are not on the WIRES layer
    assert len(report.unsupported) > 0
    assert all("@" in item for item in report.unsupported)


def test_excel_export_sheets(window: MainWindow, tmp_path: Path) -> None:
    wire_id = _wire_two_nodes(window)
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.edit_wire_field(wire_id, "cross_section", "0.35")
    window.edit_wire_field(wire_id, "color", "B")
    window.edit_wire_field(wire_id, "wire_type", "FLRY-A")
    path = tmp_path / "tables.xlsx"
    assert window.export_excel(path) is True
    from openpyxl import load_workbook

    workbook = load_workbook(path, read_only=True)
    assert "Pins" in workbook.sheetnames
    assert "Wires" in workbook.sheetnames
    pins_sheet = workbook["Pins"]
    rows = list(pins_sheet.iter_rows(min_row=2, values_only=True))
    assert len(rows) == 7  # ECU 4 pins + CONNECTOR 3 pins
    wires_sheet = workbook["Wires"]
    wire_rows = list(wires_sheet.iter_rows(min_row=2, values_only=True))
    assert len(wire_rows) == 1
    assert wire_rows[0][0] == "912/5_0.35 B FLRY-A"


def test_excel_roundtrip(window: MainWindow, tmp_path: Path) -> None:
    wire_id = _wire_two_nodes(window)
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.edit_wire_field(wire_id, "cross_section", "0.35")
    window.edit_wire_field(wire_id, "color", "B")
    window.edit_wire_field(wire_id, "wire_type", "FLRY-A")
    path = tmp_path / "tables.xlsx"
    window.export_excel(path)
    project, layout = import_xlsx(path)
    assert len(project.nodes) == 2
    assert len(project.wires) == 1
    wire = next(iter(project.wires.values()))
    assert wire.segment_ref == "912/5"
    assert wire.cross_section == "0.35"
    assert wire.color == "B"
    assert wire.wire_type == "FLRY-A"
    kinds = {node.kind for node in project.nodes.values()}
    assert kinds == {"ECU", "CONNECTOR"}
    assert len(layout.positions) == 2


def test_window_import_excel_replaces_project(window: MainWindow, tmp_path: Path) -> None:
    _wire_two_nodes(window)
    path = tmp_path / "tables.xlsx"
    window.export_excel(path)
    window.import_excel(path)
    assert len(window.project.nodes) == 2
    assert len(window.project.wires) == 1
    assert len(window.node_items()) == 2
    assert window.undo_stack.count() == 0


def test_excel_export_direct(tmp_path: Path) -> None:
    from msees.ui1.domain.model import Endpoint, Project
    from msees.ui1.scene.layout import LayoutModel

    project = Project()
    layout = LayoutModel()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    layout.set(ecu.id, 0.0, 0.0)
    layout.set(connector.id, 300.0, 0.0)
    project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/5",
        color="B",
    )
    path = export_xlsx(project, layout, tmp_path / "direct.xlsx")
    assert path.exists()
    loaded, _ = import_xlsx(path)
    assert len(loaded.wires) == 1
