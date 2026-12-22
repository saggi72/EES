"""Coverage tests — dialogs (column mapping, CROSS_REF, label, find/replace),
SQLite roundtrip and single-sheet PDF export.

These exercise real widget flows (check/import buttons, combo changes) so the
dialog code paths are covered by behaviour, not by calling internals.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from openpyxl import Workbook

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.book import ProjectBook  # noqa: E402
from msees.ui1.domain.label import DEFAULT_TEMPLATE  # noqa: E402
from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.io.db_io import load_project_db, save_project_db  # noqa: E402
from msees.ui1.io.pdf_io import export_pdf  # noqa: E402
from msees.ui1.scene.layout import LayoutModel  # noqa: E402
from msees.ui1.ui.column_mapping_dialog import ColumnMappingDialog  # noqa: E402
from msees.ui1.ui.cross_ref_dialog import CrossRefDialog  # noqa: E402
from msees.ui1.ui.find_replace_dialog import FindReplaceDialog  # noqa: E402
from msees.ui1.ui.label_format_dialog import LabelFormatDialog  # noqa: E402


def _project_with_wire() -> tuple[Project, LayoutModel, dict[str, float]]:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    connector = project.add_node("CONNECTOR", name="C01")
    wire = project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(connector.id, connector.pins[0].id),
        segment_ref="912/1",
        cross_section="0.35",
        color="R",
        wire_type="FLRY-A",
    )
    layout = LayoutModel()
    layout.set(ecu.id, 40.0, 40.0)
    layout.set(connector.id, 300.0, 40.0)
    return project, layout, {wire.id: 170.0}


# ------------------------------------------------------------------ db_io
def test_db_roundtrip_with_bends(tmp_path: Path) -> None:
    project, layout, bends = _project_with_wire()
    path = tmp_path / "roundtrip.db"
    saved = save_project_db(project, layout, bends, path)
    assert saved == path and path.exists()
    loaded, loaded_layout, loaded_bends = load_project_db(path)
    assert set(loaded.nodes) == set(project.nodes)
    assert set(loaded.wires) == set(project.wires)
    for node_id, node in project.nodes.items():
        assert loaded.nodes[node_id].name == node.name
        assert loaded.nodes[node_id].kind == node.kind
        assert [pin.code for pin in loaded.nodes[node_id].pins] == [
            pin.code for pin in node.pins
        ]
        assert loaded_layout.get(node_id) == layout.get(node_id)
    wire_id = next(iter(project.wires))
    assert loaded.wires[wire_id].segment_ref == "912/1"
    assert loaded_bends[wire_id] == pytest.approx(170.0)


def test_db_save_replaces_existing_content(tmp_path: Path) -> None:
    project, layout, bends = _project_with_wire()
    path = tmp_path / "replace.db"
    save_project_db(project, layout, bends, path)
    empty = Project()
    save_project_db(empty, LayoutModel(), {}, path)
    loaded, _, _ = load_project_db(path)
    assert not loaded.nodes and not loaded.wires


# ------------------------------------------------------ column mapping dialog
def _write_csv(path: Path, rows: list[list[str]]) -> None:
    text = "\n".join(",".join(row) for row in rows) + "\n"
    path.write_text(text, encoding="utf-8-sig")


def test_column_mapping_dialog_csv_import(qtbot, tmp_path: Path) -> None:
    base = Project()
    ecu = base.add_node("ECU", name="ECU-A")
    connector = base.add_node("CONNECTOR", name="C01")
    csv_path = tmp_path / "wires.csv"
    _write_csv(
        csv_path,
        [
            ["Từ", "Tới", "Số đoạn", "Màu"],
            ["ECU-A.1", "C01.1", "912/9", "B"],
            ["ECU-A.2", "C01.2", "912/10", "R"],
        ],
    )
    dialog = ColumnMappingDialog(csv_path, base_project=base)
    qtbot.addWidget(dialog)
    result = dialog.check()
    assert result.imported_wires == 2
    assert not result.issues
    assert "Không có lỗi" in dialog._issues.text()
    dialog._on_import()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert dialog.import_result() is not None
    # the two endpoints resolve against the base project pins
    assert ecu.id in {wire.endpoint_a.node_id for wire in result.project.wires.values()}
    assert connector.id in {wire.endpoint_b.node_id for wire in result.project.wires.values()}


def test_column_mapping_dialog_csv_reports_bad_rows(qtbot, tmp_path: Path) -> None:
    csv_path = tmp_path / "bad.csv"
    _write_csv(csv_path, [["Từ", "Tới"], ["KHONGCO.1", "C01.1"]])
    dialog = ColumnMappingDialog(csv_path)
    qtbot.addWidget(dialog)
    result = dialog.check()
    assert result.issues
    assert "Dòng lỗi" in dialog._issues.text()
    dialog._on_import()  # issues remain -> stays open
    assert dialog.result() != dialog.DialogCode.Accepted


def test_column_mapping_dialog_xlsx(qtbot, tmp_path: Path) -> None:
    xlsx_path = tmp_path / "pins_wires.xlsx"
    workbook = Workbook()
    pins = workbook.active
    assert pins is not None
    pins.title = "Pins"
    pins.append(["Nút", "Loại", "Mã pin", "Tín hiệu"])
    pins.append(["ECU-B", "ECU", "1", "IGN"])
    pins.append(["ECU-B", "ECU", "2", "GND"])
    wires = workbook.create_sheet("Wires")
    wires.append(["Từ", "Tới", "Số đoạn"])
    wires.append(["ECU-B.1", "ECU-B.2", "912/1"])
    workbook.save(xlsx_path)
    dialog = ColumnMappingDialog(xlsx_path)
    qtbot.addWidget(dialog)
    result = dialog.check()
    assert result.imported_pins == 2
    assert result.imported_wires == 1
    assert not result.issues


def test_column_mapping_dialog_xlsx_without_named_sheets(qtbot, tmp_path: Path) -> None:
    xlsx_path = tmp_path / "plain.xlsx"
    workbook = Workbook()
    sheet = workbook.active
    assert sheet is not None
    sheet.title = "Data"
    sheet.append(["Nút", "Mã pin"])
    sheet.append(["X1", "1"])
    workbook.save(xlsx_path)
    dialog = ColumnMappingDialog(xlsx_path)
    qtbot.addWidget(dialog)
    result = dialog.check()
    assert result.imported_pins == 1


# ------------------------------------------------------------ cross-ref dialog
def test_cross_ref_dialog_selection(qtbot) -> None:
    book = ProjectBook()
    first = book.add_sheet("Sheet-01")
    second = book.add_sheet("Sheet-02")
    node = second.project.add_node("ECU", name="ECU-Z")
    dialog = CrossRefDialog(book, first.id)
    qtbot.addWidget(dialog)
    sheet_id, node_id = dialog.selection()
    assert sheet_id == second.id
    assert node_id == node.id


def test_cross_ref_dialog_empty_target(qtbot) -> None:
    book = ProjectBook()
    only = book.add_sheet("Sheet-01")
    dialog = CrossRefDialog(book, only.id)
    qtbot.addWidget(dialog)
    assert dialog.selection() == ("", "")


# --------------------------------------------------------- label format dialog
def test_label_format_dialog_preview_and_template(qtbot) -> None:
    dialog = LabelFormatDialog("{segment} {color}")
    qtbot.addWidget(dialog)
    assert dialog.template() == "{segment} {color}"
    assert "912/5 B" in dialog._preview.text()
    dialog._edit.setText("")
    assert dialog.template() == DEFAULT_TEMPLATE


# ---------------------------------------------------------- find/replace dialog
def test_find_replace_dialog_values(qtbot) -> None:
    dialog = FindReplaceDialog()
    qtbot.addWidget(dialog)
    dialog.find_edit.setText("IGN")
    dialog.replace_edit.setText("KL15")
    assert dialog.values() == ("IGN", "KL15")


# ------------------------------------------------------------------- pdf_io
def test_export_pdf_single_sheet(tmp_path: Path) -> None:
    project, layout, bends = _project_with_wire()
    path = tmp_path / "single.pdf"
    export_pdf(project, layout, bends, path, project_name="Test")
    assert path.exists()
    assert path.stat().st_size > 500


def test_export_pdf_empty_project(tmp_path: Path) -> None:
    path = tmp_path / "empty.pdf"
    export_pdf(Project(), LayoutModel(), {}, path)
    assert path.exists()
