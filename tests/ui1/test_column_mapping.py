"""F-C tests — column mapping for Excel/CSV import and configurable labels.

Acceptance: import ``tools/templates/pins_wires_template.xlsx`` with renamed
columns; change the label convention and the canvas labels follow.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from openpyxl import load_workbook

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.label import DEFAULT_TEMPLATE, format_wire_label  # noqa: E402
from msees.ui1.domain.model import Endpoint, Project, Wire  # noqa: E402
from msees.ui1.io.column_mapping import (  # noqa: E402
    PIN_FIELDS,
    WIRE_FIELDS,
    detect_mapping,
    import_mapped,
    preview_rows,
    read_csv_table,
    read_xlsx_sheets,
)
from msees.ui1.io.label_config import (  # noqa: E402
    load_label_template,
    save_label_template,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402

TEMPLATE_XLSX = (
    Path(__file__).resolve().parents[2] / "tools" / "templates" / "pins_wires_template.xlsx"
)


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def _sample_wire() -> Wire:
    return Wire(
        id="w1",
        endpoint_a=Endpoint("a", "1"),
        endpoint_b=Endpoint("b", "2"),
        wire_number="912/5",
        segment_ref="912/5",
        cross_section="0.35",
        color="B",
        wire_type="FLRY-A",
    )


def test_detect_mapping_vietnamese_headers() -> None:
    headers = ["Nút", "Loại", "Mã pin", "Tín hiệu"]
    mapping = detect_mapping(headers, PIN_FIELDS)
    assert mapping == {"node": 0, "kind": 1, "pin": 2, "signal": 3}
    wire_mapping = detect_mapping(
        ["Nhãn", "Từ", "Tới", "Số đoạn", "Tiết diện", "Màu", "Loại dây", "Dài (mm)"],
        WIRE_FIELDS,
    )
    assert wire_mapping["from"] == 1
    assert wire_mapping["to"] == 2
    assert wire_mapping["color"] == 5


def test_detect_mapping_unknown_headers_returns_none() -> None:
    mapping = detect_mapping(["A", "B", "C"], PIN_FIELDS)
    assert mapping == {"node": None, "kind": None, "pin": None, "signal": None}


def test_preview_rows_limits_to_ten() -> None:
    rows = [[str(index)] for index in range(25)]
    assert len(preview_rows(rows)) == 10
    assert preview_rows(rows)[0] == ["0"]


def _renamed_template(tmp_path: Path) -> Path:
    """Copy the template with renamed headers (user-adjusted mapping needed)."""
    workbook = load_workbook(TEMPLATE_XLSX)
    pins = workbook["Pins"]
    pins["A1"] = "Node Name"
    pins["B1"] = "Node Type"
    pins["C1"] = "Pin Code"
    pins["D1"] = "Signal"
    wires = workbook["Wires"]
    wires["A1"] = "Label"
    wires["B1"] = "From"
    wires["C1"] = "To"
    wires["D1"] = "Seg"
    wires["E1"] = "CS"
    wires["F1"] = "Colour"
    wires["G1"] = "Type"
    wires["H1"] = "Len"
    path = tmp_path / "renamed_template.xlsx"
    workbook.save(path)
    return path


def test_import_template_with_renamed_columns(tmp_path: Path) -> None:
    path = _renamed_template(tmp_path)
    sheets = read_xlsx_sheets(path)
    pin_table = sheets["Pins"]
    wire_table = sheets["Wires"]
    # auto-detection cannot know the renamed headers
    assert detect_mapping(pin_table[0], PIN_FIELDS)["node"] is None
    # the user maps them manually
    pin_mapping = {"node": 0, "kind": 1, "pin": 2, "signal": 3}
    wire_mapping = {
        "from": 1,
        "to": 2,
        "segment": 3,
        "cross_section": 4,
        "color": 5,
        "wire_type": 6,
    }
    result = import_mapped(pin_table, wire_table, pin_mapping, wire_mapping)
    assert result.issues == []
    assert result.imported_pins == 12
    assert result.imported_wires == 3
    assert {node.name for node in result.project.nodes.values()} == {
        "ECU-A",
        "X1",
        "F1",
        "M1",
        "SPL-1",
    }
    first_wire = next(iter(result.project.wires.values()))
    assert first_wire.segment_ref == "912/5"
    assert first_wire.cross_section == "0.35"
    assert first_wire.color == "B"
    assert first_wire.wire_type == "FLRY-A"


def test_import_reports_missing_pin() -> None:
    pin_table = (["Nút", "Loại", "Mã pin", "Tín hiệu"], [["ECU-A", "ECU", "1", "IGN"]])
    wire_table = (
        ["Từ", "Tới", "Số đoạn", "Tiết diện", "Màu", "Loại dây"],
        [["ECU-A.1", "X9.9", "912/5", "0.35", "B", "FLRY-A"]],
    )
    result = import_mapped(
        pin_table,
        wire_table,
        {"node": 0, "kind": 1, "pin": 2, "signal": 3},
        {"from": 0, "to": 1, "segment": 2, "cross_section": 3, "color": 4, "wire_type": 5},
    )
    assert len(result.issues) == 1
    assert "Thiếu pin" in result.issues[0].message
    assert result.issues[0].row == 2
    assert result.imported_wires == 0


def test_import_reports_duplicate_pin() -> None:
    pin_table = (
        ["Nút", "Loại", "Mã pin", "Tín hiệu"],
        [["ECU-A", "ECU", "1", "IGN"], ["ECU-A", "ECU", "1", "IGN-dup"]],
    )
    result = import_mapped(
        pin_table,
        None,
        {"node": 0, "kind": 1, "pin": 2, "signal": 3},
        {},
    )
    assert len(result.issues) == 1
    assert "Pin trùng" in result.issues[0].message
    assert result.imported_pins == 1


def test_import_reports_duplicate_wire() -> None:
    pin_table = (
        ["Nút", "Loại", "Mã pin", "Tín hiệu"],
        [["ECU-A", "ECU", "1", "IGN"], ["X1", "CONNECTOR", "1", "SIG"]],
    )
    wire_table = (
        ["Từ", "Tới", "Số đoạn", "Tiết diện", "Màu", "Loại dây"],
        [
            ["ECU-A.1", "X1.1", "912/5", "0.35", "B", "FLRY-A"],
            ["X1.1", "ECU-A.1", "912/6", "0.5", "R", "FLRY-B"],
        ],
    )
    result = import_mapped(
        pin_table,
        wire_table,
        {"node": 0, "kind": 1, "pin": 2, "signal": 3},
        {"from": 0, "to": 1, "segment": 2, "cross_section": 3, "color": 4, "wire_type": 5},
    )
    assert len(result.issues) == 1
    assert "Dây trùng" in result.issues[0].message
    assert result.imported_wires == 1


def test_import_reports_missing_required_column() -> None:
    wire_table = (["Từ", "Số đoạn"], [["ECU-A.1", "912/5"]])
    result = import_mapped(
        None,
        wire_table,
        {},
        {
            "from": 0,
            "to": None,
            "segment": 1,
            "cross_section": None,
            "color": None,
            "wire_type": None,
        },
    )
    assert len(result.issues) == 1
    assert "Thiếu cột bắt buộc" in result.issues[0].message
    assert "to" in result.issues[0].message


def test_csv_import_into_base_project(tmp_path: Path) -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="X1")
    csv_path = tmp_path / "wires.csv"
    csv_path.write_text(
        "From,To,Seg,CS,Colour,Type\nECU-A.1,X1.1,912/5,0.35,B,FLRY-A\n",
        encoding="utf-8",
    )
    headers, rows = read_csv_table(csv_path)
    assert headers == ["From", "To", "Seg", "CS", "Colour", "Type"]
    result = import_mapped(
        None,
        (headers, rows),
        {},
        {"from": 0, "to": 1, "segment": 2, "cross_section": 3, "color": 4, "wire_type": 5},
        base_project=project,
    )
    assert result.issues == []
    assert result.imported_wires == 1
    wire = next(iter(result.project.wires.values()))
    assert wire.endpoint_a == Endpoint(ecu.id, ecu.pins[0].id)
    assert wire.endpoint_b == Endpoint(connector.id, connector.pins[0].id)


def test_label_default_template_unchanged() -> None:
    assert format_wire_label(_sample_wire()) == "912/5_0.35 B FLRY-A"
    assert DEFAULT_TEMPLATE == "{segment}_{cross_section} {color} {wire_type}"


def test_label_template_custom() -> None:
    wire = _sample_wire()
    assert format_wire_label(wire, "{color}-{segment}") == "B-912/5"
    assert format_wire_label(wire, "{segment}/{cross_section} [{color}]") == "912/5/0.35 [B]"
    # empty fields collapse cleanly
    wire.color = ""
    assert format_wire_label(wire) == "912/5_0.35 FLRY-A"


def test_label_config_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "label_format.json"
    save_label_template("{color} {segment}", path)
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == 1
    assert load_label_template(path) == "{color} {segment}"
    assert load_label_template(tmp_path / "missing.json") == DEFAULT_TEMPLATE


def test_set_label_template_changes_canvas_labels(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    wire_id = next(iter(window.project.wires))
    window.edit_wire_field(wire_id, "segment_ref", "912/5")
    window.edit_wire_field(wire_id, "cross_section", "0.35")
    window.edit_wire_field(wire_id, "color", "B")
    window.edit_wire_field(wire_id, "wire_type", "FLRY-A")
    item = window._wire_items[wire_id]
    assert item.label_text() == "912/5_0.35 B FLRY-A"
    window.set_label_template("{color}-{segment}")
    assert item.label_text() == "B-912/5"
    # the wire table follows too (column 0 is the label)
    assert window.wire_table.item(0, 0).text() == "B-912/5"
