"""T8 tests — drawing frame A3/A4 with title block, page size persistence,
multi-sheet pages.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.domain.book import PAGE_SIZES  # noqa: E402
from msees.ui1.io.project_io import load_book, save_book  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def test_page_sizes_defined() -> None:
    assert PAGE_SIZES["A3"] == (420.0, 297.0)
    assert PAGE_SIZES["A4"] == (297.0, 210.0)


def test_default_frame_is_a3(window: MainWindow) -> None:
    assert window.page_size() == "A3"
    assert window._sheet_frame.page_size() == (420.0, 297.0)


def test_switch_to_a4_resizes_frame(window: MainWindow) -> None:
    window.set_page_size("A4")
    assert window.page_size() == "A4"
    assert window._sheet_frame.page_size() == (297.0, 210.0)


def test_invalid_page_size_keeps_current(window: MainWindow) -> None:
    window.set_page_size("A0")
    assert window.page_size() == "A3"
    bar = window.statusBar()
    assert bar is not None
    assert "không hợp lệ" in bar.currentMessage()


def test_title_block_inside_frame_bottom_right(window: MainWindow) -> None:
    window.set_page_size("A4")
    width, height = window._sheet_frame.page_size()
    pos = window._title_block_item.pos()
    rect = window._title_block_item.boundingRect()
    # fully inside the frame
    assert pos.x() >= 0.0
    assert pos.y() >= 0.0
    assert pos.x() + rect.width() <= width
    assert pos.y() + rect.height() <= height
    # anchored to the bottom-right corner (ISO 7200 style)
    assert pos.x() + rect.width() >= width - 20.0
    assert pos.y() + rect.height() >= height - 20.0


def test_page_size_persists_per_sheet(window: MainWindow, tmp_path: Path) -> None:
    window.set_page_size("A4")
    path = tmp_path / "pages.msees"
    save_book(window.book, path)
    loaded = load_book(path)
    assert loaded.active().page_size == "A4"


def test_page_size_defaults_when_missing_in_json(tmp_path: Path) -> None:
    # a v3 file written before page_size existed still opens as A3
    import json

    path = tmp_path / "old.msees"
    data = {
        "format_version": 3,
        "active_sheet": 0,
        "sheets": [
            {
                "id": "s1",
                "name": "Sheet-01",
                "title_block": {},
                "engineering": {"nodes": [], "wires": [], "connector_pairs": []},
                "layout": {"positions": {}, "wire_bends": {}},
            }
        ],
    }
    path.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_book(path)
    assert loaded.active().page_size == "A3"


def test_v1_project_still_opens_with_frame(tmp_path: Path) -> None:
    import json

    path = tmp_path / "v1.msees"
    data = {
        "format_version": 1,
        "engineering": {"nodes": [], "wires": [], "connector_pairs": []},
        "layout": {"positions": {}, "wire_bends": {}},
    }
    path.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_book(path)
    assert loaded.active().page_size == "A3"


def test_multi_sheet_each_has_own_page_size(window: MainWindow) -> None:
    window.set_page_size("A4")
    window.add_sheet()
    # the new sheet starts at the default A3
    assert window.page_size() == "A3"
    window.set_page_size("A4")
    first = window.book.sheets[0]
    second = window.book.sheets[1]
    assert first.page_size == "A4"
    assert second.page_size == "A4"


def test_frame_renders(window: MainWindow) -> None:
    from PyQt6.QtGui import QImage, QPainter

    image = QImage(300, 220, QImage.Format.Format_ARGB32)
    image.fill(0)
    painter = QPainter(image)
    window.canvas.render(painter)
    painter.end()
    assert not image.isNull()
