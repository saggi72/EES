"""Dock layout tests — the data tables dock (pop up / re-dock / close) and the
fixed command dock at the bottom of the window.

Acceptance: the pin/wire/validation tables live in a bottom dock that can
float, be dragged back and be closed; the command bar stays fixed at the very
bottom; the view menu action follows the dock's visibility; the layout is
remembered across sessions.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QSettings, Qt
from PyQt6.QtWidgets import QDockWidget

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.window import MainWindow  # noqa: E402


def _settings(tmp_path: Path) -> QSettings:
    return QSettings(str(tmp_path / "ui1.ini"), QSettings.Format.IniFormat)


@pytest.fixture()
def window(qtbot, tmp_path: Path) -> MainWindow:
    win = MainWindow(settings=_settings(tmp_path))
    qtbot.addWidget(win)
    return win


def test_tables_dock_defaults(window: MainWindow) -> None:
    dock = window._tables_dock
    assert isinstance(dock, QDockWidget)
    assert dock.windowTitle() == "Bảng dữ liệu"
    assert dock.widget() is window._tables
    assert window.dockWidgetArea(dock) == Qt.DockWidgetArea.BottomDockWidgetArea
    features = dock.features()
    assert features & QDockWidget.DockWidgetFeature.DockWidgetMovable
    assert features & QDockWidget.DockWidgetFeature.DockWidgetFloatable
    assert features & QDockWidget.DockWidgetFeature.DockWidgetClosable


def test_command_dock_is_fixed(window: MainWindow) -> None:
    dock = window._command_dock
    assert dock.features() == QDockWidget.DockWidgetFeature.NoDockWidgetFeatures
    assert dock.titleBarWidget() is not None
    assert window.dockWidgetArea(dock) == Qt.DockWidgetArea.BottomDockWidgetArea
    menu = window.createPopupMenu()
    assert menu is not None
    assert dock.toggleViewAction() not in menu.actions()


def test_tables_dock_floats_and_redocks(window: MainWindow) -> None:
    window.show()
    dock = window._tables_dock
    dock.setFloating(True)
    assert dock.isFloating()
    dock.setFloating(False)
    assert not dock.isFloating()
    assert window.dockWidgetArea(dock) == Qt.DockWidgetArea.BottomDockWidgetArea
    # the tables still work after the round trip
    window.on_drop("ECU", 0.0, 0.0)
    assert window._pin_table.rowCount() > 0


def test_tables_menu_action_syncs_with_close(window: MainWindow) -> None:
    window.show()
    action = window._panel_actions["Bảng dữ liệu"]
    assert action.isChecked()
    window._tables_dock.close()
    assert not action.isChecked()
    assert not window._tables_dock.isVisibleTo(window)
    action.trigger()
    assert action.isChecked()
    assert window._tables_dock.isVisibleTo(window)


def test_tables_dock_visibility_persisted(qtbot, tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    first = MainWindow(settings=settings)
    qtbot.addWidget(first)
    first.show()
    first._tables_dock.close()
    first.save_layout()
    first.close()
    assert settings.value("dock_tables_visible") is not None
    second = MainWindow(settings=settings)
    qtbot.addWidget(second)
    second.show()
    assert not second._tables_dock.isVisible()
    assert not second._panel_actions["Bảng dữ liệu"].isChecked()


def test_stale_layout_state_is_ignored(qtbot, tmp_path: Path) -> None:
    # a state saved before the tables/command docks existed has no
    # layout_version and must not squeeze the new bottom docks
    settings = _settings(tmp_path)
    first = MainWindow(settings=settings)
    qtbot.addWidget(first)
    first.show()
    first._tables_dock.close()
    first.save_layout()
    first.close()
    settings.remove("layout_version")
    settings.remove("dock_tables_visible")
    second = MainWindow(settings=settings)
    qtbot.addWidget(second)
    second.show()
    assert second._tables_dock.isVisibleTo(second)
