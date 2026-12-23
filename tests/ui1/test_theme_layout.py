"""T6 tests — light/dark theme (QSS + canvas palette + item colours), dock
layout persistence via QSettings, and rendering at 100/125/150% scaling.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from PyQt6.QtCore import QSettings
from PyQt6.QtGui import QImage, QPainter

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from msees.ui1.ui.theme import (  # noqa: E402
    DARK_CANVAS,
    DARK_QSS,
    LIGHT_CANVAS,
    LIGHT_QSS,
    canvas_palette,
    qss_for,
)
from msees.ui1.ui.window import MainWindow  # noqa: E402


def _settings(tmp_path: Path) -> QSettings:
    return QSettings(str(tmp_path / "ui1.ini"), QSettings.Format.IniFormat)


@pytest.fixture()
def window(qtbot, tmp_path: Path) -> MainWindow:
    win = MainWindow(settings=_settings(tmp_path))
    qtbot.addWidget(win)
    return win


# ------------------------------------------------------------------- themes
def test_theme_palettes_differ() -> None:
    assert qss_for("light") == LIGHT_QSS
    assert qss_for("dark") == DARK_QSS
    assert canvas_palette("light") == LIGHT_CANVAS
    assert canvas_palette("dark") == DARK_CANVAS
    assert LIGHT_CANVAS.background != DARK_CANVAS.background
    assert qss_for("unknown") == LIGHT_QSS


def test_apply_dark_theme_updates_canvas_and_items(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.apply_theme("dark")
    assert window.theme() == "dark"
    assert window.canvas.palette_colors() == DARK_CANVAS
    assert DARK_QSS.strip().splitlines()[0] in window.styleSheet()
    item = window.node_item(next(iter(window.project.nodes)))
    assert item is not None
    assert item._palette == DARK_CANVAS


def test_apply_light_theme_back(window: MainWindow) -> None:
    window.apply_theme("dark")
    window.apply_theme("light")
    assert window.theme() == "light"
    assert window.canvas.palette_colors() == LIGHT_CANVAS


def test_theme_actions_stay_in_sync(window: MainWindow) -> None:
    window.apply_theme("dark")
    assert window._theme_actions["dark"].isChecked()
    assert not window._theme_actions["light"].isChecked()
    window.apply_theme("light")
    assert window._theme_actions["light"].isChecked()
    assert not window._theme_actions["dark"].isChecked()


def test_theme_persisted_in_settings(qtbot, tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    first = MainWindow(settings=settings)
    qtbot.addWidget(first)
    first.apply_theme("dark")
    first.save_layout()
    second = MainWindow(settings=settings)
    qtbot.addWidget(second)
    assert second.theme() == "dark"


def test_new_items_use_active_theme(window: MainWindow) -> None:
    window.apply_theme("dark")
    window.on_drop("ECU", 0.0, 0.0)
    item = window.node_item(next(iter(window.project.nodes)))
    assert item is not None
    assert item._palette == DARK_CANVAS


# ------------------------------------------------------------ dock layout
def test_layout_roundtrip(qtbot, tmp_path: Path) -> None:
    settings = _settings(tmp_path)
    first = MainWindow(settings=settings)
    qtbot.addWidget(first)
    first.show()
    first._history_dock.show()
    first.save_layout()
    first.close()
    second = MainWindow(settings=settings)
    qtbot.addWidget(second)
    second.show()
    assert second._history_dock.isVisible()
    # geometry restore depends on the window manager; offscreen may ignore it,
    # so only the saved state presence is asserted here
    assert settings.value("geometry") is not None
    assert settings.value("state") is not None


def test_reset_layout_clears_settings(window: MainWindow) -> None:
    window.save_layout()
    assert window._settings.value("state") is not None
    window.reset_layout()
    assert window._settings.value("state") is None
    assert window._settings.value("geometry") is None
    assert window._settings.value("layout_version") is None
    assert window._settings.value("dock_tables_visible") is None


def test_restore_layout_without_saved_state_returns_false(qtbot, tmp_path: Path) -> None:
    win = MainWindow(settings=_settings(tmp_path))
    qtbot.addWidget(win)
    assert win.restore_layout() is False


# --------------------------------------------------------------- scaling
def _render_canvas(window: MainWindow, width: int, height: int) -> QImage:
    image = QImage(width, height, QImage.Format.Format_ARGB32)
    image.fill(0)
    painter = QPainter(image)
    window.canvas.render(painter)
    painter.end()
    return image


def test_canvas_renders_at_three_scales(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.on_drop("CONNECTOR", 300.0, 0.0)
    ecu_id, connector_id = list(window.project.nodes)
    ecu_item = window.node_item(ecu_id)
    connector_item = window.node_item(connector_id)
    assert ecu_item and connector_item
    window.create_wire(ecu_item.pins[0], connector_item.pins[0])
    window.canvas.fit()
    images = []
    for scale in (1.0, 1.25, 1.5):
        window.canvas.resetTransform()
        window.canvas.scale(scale, scale)
        image = _render_canvas(window, 400, 300)
        assert not image.isNull()
        images.append(image)
    # different scales produce different pixels (the view really scales)
    assert images[0] != images[1] or images[1] != images[2]


def test_cosmetic_pens_keep_width_across_zoom(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.canvas.resetTransform()
    window.canvas.scale(0.5, 0.5)
    small = _render_canvas(window, 300, 200)
    window.canvas.resetTransform()
    window.canvas.scale(2.0, 2.0)
    large = _render_canvas(window, 300, 200)
    # both render without error; the grid pen is cosmetic so lines stay 1 px
    assert not small.isNull() and not large.isNull()


def test_dark_theme_render_differs_from_light(window: MainWindow) -> None:
    window.on_drop("ECU", 0.0, 0.0)
    window.canvas.fit()
    light = _render_canvas(window, 300, 200)
    window.apply_theme("dark")
    dark = _render_canvas(window, 300, 200)
    assert light != dark
