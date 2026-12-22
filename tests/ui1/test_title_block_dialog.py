"""T22 tests — title-block editor dialog: edit sheet name and title-block
fields, apply writes them back, the canvas title block and tab bar follow.
"""

from __future__ import annotations

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.title_block_dialog import TitleBlockDialog  # noqa: E402
from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot) -> MainWindow:
    win = MainWindow()
    qtbot.addWidget(win)
    return win


def test_dialog_prefills_current_values(window: MainWindow) -> None:
    sheet = window.book.active()
    sheet.title_block.title = "Sơ đồ chính"
    dialog = TitleBlockDialog(sheet)
    assert dialog.sheet_name.text() == sheet.name
    assert dialog.title.text() == "Sơ đồ chính"


def test_apply_writes_fields_back(window: MainWindow) -> None:
    sheet = window.book.active()
    dialog = TitleBlockDialog(sheet)
    dialog.sheet_name.setText("Trang-1")
    dialog.title.setText("Sơ đồ điện xe")
    dialog.drawing_no.setText("MS-001")
    dialog.revision.setText("A")
    dialog.author.setText("NV A")
    dialog.date.setText("2026-12-23")
    dialog.apply()
    assert sheet.name == "Trang-1"
    assert sheet.title_block.title == "Sơ đồ điện xe"
    assert sheet.title_block.drawing_no == "MS-001"
    assert sheet.title_block.revision == "A"
    assert sheet.title_block.author == "NV A"
    assert sheet.title_block.date == "2026-12-23"


def test_apply_empty_name_keeps_old(window: MainWindow) -> None:
    sheet = window.book.active()
    old_name = sheet.name
    dialog = TitleBlockDialog(sheet)
    dialog.sheet_name.setText("   ")
    dialog.apply()
    assert sheet.name == old_name


def test_title_block_item_shows_new_title(window: MainWindow) -> None:
    sheet = window.book.active()
    dialog = TitleBlockDialog(sheet)
    dialog.title.setText("BAN VE MOI")
    dialog.apply()
    window._update_title_block()
    lines = window._title_block_item.fields()
    assert any("BAN VE MOI" in value for _, value in lines)


def test_sheet_tab_follows_rename(window: MainWindow) -> None:
    sheet = window.book.active()
    dialog = TitleBlockDialog(sheet)
    dialog.sheet_name.setText("Trang-X")
    dialog.apply()
    window._rebuild_sheet_tabs()
    assert window._sheet_tabs.tabText(0) == "Trang-X"
