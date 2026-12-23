"""F-G tests — UI polish: F1 help matches reality, panels toggle, status bar fits.

Acceptance: the F1 list matches the real shortcuts, panels can be hidden and
shown, the status bar is not cut at 1100x750, and Vietnamese text renders.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QAction

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


@pytest.fixture()
def window(qtbot, tmp_path: Path) -> MainWindow:
    # hermetic settings: the real registry may hold a hidden tables dock
    settings = QSettings(str(tmp_path / "ui1.ini"), QSettings.Format.IniFormat)
    win = MainWindow(settings=settings)
    qtbot.addWidget(win)
    return win


def _action_shortcuts(window: MainWindow) -> set[str]:
    """Return every shortcut string bound to a QAction of the window."""
    shortcuts: set[str] = set()
    for action in window.findChildren(QAction):
        shortcut = action.shortcut().toString()
        if shortcut:
            shortcuts.add(shortcut)
    return shortcuts


def test_f1_help_lists_every_real_shortcut(window: MainWindow) -> None:
    help_text = window.shortcut_help_text()
    real = _action_shortcuts(window)
    # every real QAction shortcut is documented
    for shortcut in real:
        assert shortcut in help_text, f"shortcut {shortcut} missing from F1 help"
    # every shortcut documented in the help exists as a real action
    documented = {"Ctrl+S", "Ctrl+O", "Ctrl+C", "Ctrl+V", "Ctrl+D", "Ctrl+Z", "Ctrl+Y", "F5", "F1"}
    for shortcut in documented:
        assert shortcut in real, f"documented shortcut {shortcut} has no action"
    # Delete is bound through QKeySequence.StandardKey.Delete (Qt prints "Del")
    assert "Del" in real or "Delete" in real


def test_f1_help_mentions_mouse_actions(window: MainWindow) -> None:
    help_text = window.shortcut_help_text()
    assert "Space" in help_text
    assert "zoom" in help_text
    assert "Wire mode" in help_text
    assert "CROSS_REF" in help_text


def test_panels_toggle(window: MainWindow) -> None:
    window.show()
    assert window._palette.isVisibleTo(window) or not window.isVisible()
    actions = window._panel_actions
    palette_action = actions["Bảng công cụ (trái)"]
    palette_action.setChecked(False)
    assert not window._palette.isVisibleTo(window)
    palette_action.setChecked(True)
    assert window._palette.isVisibleTo(window)
    properties_action = actions["Thuộc tính (phải)"]
    properties_action.setChecked(False)
    assert not window._properties.isVisibleTo(window)
    properties_action.setChecked(True)
    tables_action = actions["Bảng dữ liệu"]
    tables_action.trigger()
    assert not window._tables_dock.isVisibleTo(window)
    tables_action.trigger()
    assert window._tables_dock.isVisibleTo(window)
    history_action = actions["Lịch sử thao tác"]
    history_action.setChecked(True)
    assert window._history_dock.isVisibleTo(window)
    history_action.setChecked(False)
    assert not window._history_dock.isVisibleTo(window)


def test_status_bar_fits_at_1100x750(window: MainWindow) -> None:
    window.resize(1100, 750)
    window.show()
    bar = window.statusBar()
    assert bar is not None
    # every permanent widget is fully inside the status bar width
    for label in (window._stats_label, window._zoom_label, window._coords_label):
        assert label.isVisible()
        right_edge = label.mapTo(bar, label.rect().topRight()).x()
        assert right_edge <= bar.width(), f"{label.text()} is cut off"
    assert bar.height() > 0


def test_vietnamese_text_renders(window: MainWindow) -> None:
    # Vietnamese labels are present and not mangled
    assert window.windowTitle().startswith("MS EES")
    assert "Trình soạn sơ đồ" in window.windowTitle()
    window.on_drop("ECU", 0.0, 0.0)
    window.run_validation()
    # the validation panel shows Vietnamese text
    panel = window._validation_panel
    assert panel.rowCount() > 0
    assert "Pin chưa nối" in panel.item(0, 2).text()


def test_theme_consistent(window: MainWindow) -> None:
    # one stylesheet on the window, panels inherit it
    assert "background" in window.styleSheet()
    assert window._palette.styleSheet() == ""  # inherits from the window
