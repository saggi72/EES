"""F-F tests — multiple sheets, title block, zone rulers, cross-sheet CROSS_REF.

Acceptance: two sheets, one CROSS_REF pointing at the other sheet; save/open
keeps everything; the PDF has a title block and one page per sheet.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.book import ProjectBook, Sheet, TitleBlock  # noqa: E402
from msees.ui1.domain.model import Endpoint, Project  # noqa: E402
from msees.ui1.io.project_io import (  # noqa: E402
    FORMAT_VERSION,
    dict_to_book,
    load_book,
    save_book,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


def _two_sheet_book() -> ProjectBook:
    book = ProjectBook()
    sheet_a = Sheet(
        id="sheet-a",
        name="Sheet-01",
        title_block=TitleBlock(title="Nguồn & ECU", drawing_no="EES-001", revision="A"),
    )
    ecu = sheet_a.project.add_node("ECU", name="ECU-A")
    cross = sheet_a.project.add_node("CROSS_REF", name="CR1")
    sheet_a.project.add_wire(
        Endpoint(ecu.id, ecu.pins[0].id),
        Endpoint(cross.id, cross.pins[0].id),
        segment_ref="912/5",
    )
    sheet_a.layout.set(ecu.id, 40.0, 40.0)
    sheet_a.layout.set(cross.id, 320.0, 40.0)
    sheet_b = Sheet(id="sheet-b", name="Sheet-02", title_block=TitleBlock(title="Ngoại vi"))
    connector = sheet_b.project.add_node("CONNECTOR", name="X1")
    sheet_b.layout.set(connector.id, 40.0, 40.0)
    cross.target_sheet_id = "sheet-b"
    cross.target_node_id = connector.id
    book.sheets.extend([sheet_a, sheet_b])
    return book


def test_book_roundtrip_two_sheets(tmp_path: Path) -> None:
    book = _two_sheet_book()
    path = save_book(book, tmp_path / "book.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["format_version"] == FORMAT_VERSION == 3
    assert [sheet["name"] for sheet in data["sheets"]] == ["Sheet-01", "Sheet-02"]
    loaded = load_book(path)
    assert [sheet.name for sheet in loaded.sheets] == ["Sheet-01", "Sheet-02"]
    assert loaded.sheets[0].title_block.drawing_no == "EES-001"
    cross = next(
        node for node in loaded.sheets[0].project.nodes.values() if node.kind == "CROSS_REF"
    )
    assert cross.target_sheet_id == "sheet-b"
    target = loaded.sheets[1].project.nodes[cross.target_node_id]
    assert target.name == "X1"
    assert loaded.sheets[0].layout.positions == book.sheets[0].layout.positions


def test_dict_to_book_rejects_unknown_version() -> None:
    with pytest.raises(ValueError):
        dict_to_book({"format_version": 99})


def test_v2_file_loads_as_one_sheet(tmp_path: Path) -> None:
    project = Project()
    ecu = project.add_node("ECU", name="ECU-A")
    v2 = {
        "format_version": 2,
        "engineering": {
            "nodes": [
                {
                    "id": ecu.id,
                    "kind": "ECU",
                    "name": "ECU-A",
                    "pins": [
                        {"id": pin.id, "code": pin.code, "signal_name": pin.signal_name}
                        for pin in ecu.pins
                    ],
                }
            ],
            "wires": [],
            "connector_pairs": [],
        },
        "layout": {"positions": {ecu.id: [10.0, 20.0]}, "wire_bends": {}},
    }
    path = tmp_path / "v2.json"
    path.write_text(json.dumps(v2), encoding="utf-8")
    book = load_book(path)
    assert len(book.sheets) == 1
    assert book.sheets[0].project.nodes[ecu.id].name == "ECU-A"
    assert book.sheets[0].layout.get(ecu.id) == (10.0, 20.0)


def test_window_add_sheet_keeps_data_separate(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 0.0, 0.0)
    first_sheet_nodes = set(window.project.nodes)
    assert len(first_sheet_nodes) == 1
    window.add_sheet()
    assert len(window.book.sheets) == 2
    assert window.book.active().name == "Sheet-02"
    assert window.project.nodes == {}  # new sheet is empty
    window.on_drop("CONNECTOR", 100.0, 100.0)
    assert len(window.project.nodes) == 1
    # switch back: sheet 1 still has its ECU
    window.switch_sheet(0)
    assert set(window.project.nodes) == first_sheet_nodes
    assert window._sheet_tabs.count() == 2


def test_cross_ref_jumps_to_other_sheet(qtbot) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("CROSS_REF", 0.0, 0.0)
    cross_id = next(iter(window.project.nodes))
    window.add_sheet()
    window.on_drop("CONNECTOR", 50.0, 50.0)
    target_id = next(iter(window.project.nodes))
    target_sheet_id = window.book.active().id
    window.switch_sheet(0)
    window.set_cross_ref(cross_id, target_sheet_id, target_id)
    assert window.book.active().name == "Sheet-01"
    window._on_node_double_clicked(cross_id)
    assert window.book.active().name == "Sheet-02"
    selected = [item for item in window._scene().selectedItems()]
    assert any(getattr(item, "node_id", None) == target_id for item in selected)


def test_window_save_open_book(qtbot, tmp_path: Path) -> None:
    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 0.0, 0.0)
    window.book.active().title_block.drawing_no = "EES-777"
    window.add_sheet()
    window.on_drop("CONNECTOR", 100.0, 100.0)
    path = tmp_path / "project.json"
    window.save_to(path)
    assert path.exists()
    # open in a fresh window
    other = MainWindow()
    qtbot.addWidget(other)
    other.open_from(path)
    assert len(other.book.sheets) == 2
    assert other.book.sheets[0].title_block.drawing_no == "EES-777"
    assert len(other.book.sheets[0].project.nodes) == 1
    assert len(other.book.sheets[1].project.nodes) == 1
    assert other._sheet_tabs.count() == 2


def test_pdf_has_two_pages_and_title_block(qtbot, tmp_path: Path) -> None:
    import shutil
    import subprocess

    window = MainWindow()
    qtbot.addWidget(window)
    window.on_drop("ECU", 0.0, 0.0)
    window.book.active().title_block.title = "Nguồn & ECU"
    window.add_sheet()
    window.on_drop("CONNECTOR", 100.0, 100.0)
    window.book.active().title_block.title = "Ngoại vi"
    path = tmp_path / "schematic.pdf"
    assert window.export_pdf(path)
    raw = path.read_bytes()
    assert raw.startswith(b"%PDF")
    assert raw.count(b"/Type /Page") >= 2  # one page per sheet
    pdftotext = shutil.which("pdftotext")
    if pdftotext is None:
        pytest.skip("pdftotext not available to verify the title block text")
    text_path = tmp_path / "schematic.txt"
    subprocess.run(
        [pdftotext, "-layout", str(path), str(text_path)],
        check=True,
        capture_output=True,
    )
    text = text_path.read_text(encoding="utf-8", errors="replace")
    assert "Sheet-01" in text
    assert "Sheet-02" in text
    assert "TBD" in text  # unknown drawing number is not invented
    assert "Project_Moi" in text
    # zone rulers: column letters and row numbers are drawn on each page
    assert "A" in text and "B" in text


def test_zone_rulers_constants() -> None:
    from msees.ui1.constants import ZONE_COL_MM, ZONE_ROW_MM

    assert ZONE_COL_MM > 0
    assert ZONE_ROW_MM > 0
